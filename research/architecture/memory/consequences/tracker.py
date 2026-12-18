"""Versioned selective invalidation for a managed SQLite snapshot and page groups."""
from collections import defaultdict
import sqlite3,os
from checkpoint import Checkpoints
from store import Conflict,Missing,digest,encode
from observe import state

def install(db):
    db.executescript('''
    CREATE TABLE identity(tag TEXT);
    INSERT INTO identity VALUES(lower(hex(randomblob(16))));
    CREATE TABLE generation(n INTEGER NOT NULL);
    INSERT INTO generation VALUES(0);
    CREATE TABLE updates(n INTEGER PRIMARY KEY,source TEXT,prior TEXT,current TEXT);
    ''')
    for table in ('inputs','post','user'):
        for op in ('insert','update','delete'):
            a='old.name' if table=='inputs' and op!='insert' else 'NULL'
            b='new.name' if table=='inputs' and op!='delete' else 'NULL'
            db.executescript(f'''
            CREATE TRIGGER watch_{table}_{op} AFTER {op} ON {table} BEGIN
              UPDATE generation SET n=n+1;
              INSERT INTO updates SELECT n,'{table}',{a},{b} FROM generation;
            END;''')

def boundary(db):
    try:
        row=db.execute('select tag from identity').fetchone()
        ddl=db.execute("select name,sql from sqlite_master where type='trigger' order by name").fetchall()
        if not row or len(ddl)!=9:raise Conflict('missing observation boundary')
        return [row[0],db.execute('pragma schema_version').fetchone()[0],digest(encode(ddl))]
    except sqlite3.Error as exc:raise Conflict('unavailable observation boundary') from exc

def clock(db):return db.execute('select n from generation').fetchone()[0]

def observe_tables(db,sql):
    seen=set()
    def note(action,a,b,dbname,origin):
        if action==sqlite3.SQLITE_READ:seen.add(a)
        return sqlite3.SQLITE_OK
    db.set_authorizer(note)
    try:db.execute('EXPLAIN '+sql).fetchall()
    finally:db.set_authorizer(None)
    return seen

def signals(db,key):
    kind,value=key.split('|',1)
    if kind=='query':
        tables=observe_tables(db,value)
        if not tables or tables-{'user','post'}:return {'*'}
        return {'table|'+x for x in tables}
    if kind=='listing':return {'dir|'+value}
    if kind in ('file','exists','setting'):return {'path|'+value}
    return {'*'}

def touch(table,before,after):
    if table!='inputs':return {'table|'+table}
    out=set()
    for path in (before,after):
        if path is None:continue
        out.add('path|'+path)
        parts=path.split('/')
        for j in range(1,len(parts)):
            folder='/'.join(parts[:j])
            out.update(('dir|'+folder,'path|'+folder))
    return out

class Tracker:
    def __init__(self,path,db,routes,groups,render):
        self.boundary=boundary(db)
        self.memory=Checkpoints(path)
        self.db=db
        self.routes=routes
        self.groups=groups
        self.render=render
        self.head=self.memory.head()
        self.views={}
        self.watch=defaultdict(set)
        self.readers=defaultdict(set)
        self.parents=defaultdict(set)
        done=set(routes)
        for group,children in groups.items():
            if group in done or not set(children)<=done:raise ValueError('expected topological group order')
            done.add(group)
            for c in children:self.parents[c].add(group)
        self.generation=None
        self.values={}
        if 'monitor' in self.memory.load(self.head):
            meta=self.memory.get(self.head,'monitor')
            if meta.get('boundary')!=self.boundary:
                self.memory.close()
                raise Conflict('observation boundary changed')
            if meta['routes']!=routes or meta['groups']!=groups:raise Conflict('definitions changed')
            self.generation=meta['generation']
            for name in routes:self._attach(name,self.memory.get(self.head,'view/'+name))
            for name in done:self.values[name]=self.memory.get(self.head,'value/'+name)
    def _attach(self,name,v):
        self.views[name]=v
        for k,edges in v['edges'].items():
            self.readers[k].add(name)
            for signal in edges:self.watch[signal].add(k)
    def _detach(self,name):
        if name not in self.views:return
        for k,edges in self.views.pop(name)['edges'].items():
            self.readers[k].discard(name)
            if not self.readers[k]:
                del self.readers[k]
                for signal in edges:
                    self.watch[signal].discard(k)
                    if not self.watch[signal]:del self.watch[signal]
    def _screen(self,full):
        if boundary(self.db)!=self.boundary:raise Conflict("unsupported schema change")
        n=clock(self.db)
        changes=self.db.execute('select * from updates where n>? order by n',(self.generation or 0,)).fetchall()
        gap=self.generation is not None and (len(changes)!=n-self.generation or any(r[0]!=self.generation+j for j,r in enumerate(changes,1)))
        if self.generation is None or gap:return n,set(self.routes),{},gap
        keys=set(self.readers) if full else set(self.watch.get('*',()))
        if not full:
            for _,*args in changes:
                for sig in touch(*args):keys.update(self.watch.get(sig,()))
        dirty={name for name,v in self.views.items() if v['unsupported']}
        reasons={}
        for k in sorted(keys):
            try:value=state(self.db,k)
            except sqlite3.Error:value=object()
            for name in self.readers[k]:
                if self.views[name]['reads'][k]!=value:
                    dirty.add(name)
                    reasons.setdefault(name,[]).append(k)
        return n,dirty,dict(keys=len(keys),total=len(self.readers),reasons=reasons),False

    def refresh(self,hook=None):
        expected=self.head
        n,dirty,screen,gap=self._screen(False)
        pending={};outputs=self.values.copy()
        changed=set()
        writes={'monitor':dict(routes=self.routes,groups=self.groups,generation=n,boundary=self.boundary)}
        blobs=[]
        for name in sorted(dirty):
            result=self.render(self.routes[name])
            support={k:sorted(signals(self.db,k)) for k in result['reads']}
            unknown=list(result['unsupported'])
            if any('*' in e for e in support.values()):unknown.append('uncovered dependency')
            v=dict(reads=result['reads'],unsupported=unknown,edges=support)
            writes['view/'+name]=pending[name]=v
            body=result['body']
            new=None if unknown else [result['status'],digest(body)]
            if new is not None:blobs.append(body)
            if name not in outputs or outputs[name]!=new:changed.add(name)
            outputs[name]=new
        # The footprint is replaced even if the answer is unchanged.
        active=set()
        for name in changed:active.update(self.parents[name])
        for name,children in self.groups.items():
            if name in active:
                vals=[outputs[c] for c in children]
                new=None if None in vals else digest(encode(vals))
                if name not in outputs or outputs[name]!=new:
                    changed.add(name)
                    active.update(self.parents[name])
                outputs[name]=new
        for k in changed:writes['value/'+k]=outputs[k]
        if hook:hook()
        self.db.execute('begin immediate')
        try:
            if boundary(self.db)!=self.boundary or clock(self.db)!=n:raise Conflict('new input during verification')
            newhead=self.memory.commit(expected,'verified preview snapshot',writes,blobs=blobs)
            for name,v in pending.items():
                self._detach(name)
                self._attach(name,v)
            self.values=outputs
            self.head,self.generation=newhead,n
        finally:self.db.rollback()
        return dict(head=self.head,sequence=n,dirty=sorted(dirty),changed=sorted(changed),groups=sorted(active),screen=screen,gap=gap)
    def publish(self,name,head,hook=None):
        self.db.execute('begin immediate')
        try:
            self.memory.db.execute('begin immediate')
            if boundary(self.db)!=self.boundary:return 'stale'
            if head!=self.head or head!=self.memory.head() or clock(self.db)!=self.generation:return 'stale'
            value=self.values[name]
            if value is None:return 'unknown'
            body=self.memory.bytes(value[1])
            if hook:hook()
            self.db.execute('insert into previews values (?,?,?)',(self.routes[name],value[0],body))
            self.db.commit()
            return 'saved'
        except Missing:return 'unavailable'
        except Conflict:return 'stale'
        finally:
            if self.db.in_transaction:self.db.rollback()
            if self.memory.db.in_transaction:self.memory.db.rollback()
    def close(self):self.memory.close()
