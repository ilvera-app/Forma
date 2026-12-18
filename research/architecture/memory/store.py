"""Small single-host reference for persistent, versioned project observations."""
import hashlib,json,sqlite3
from contextlib import contextmanager
from pathlib import Path

class Missing(Exception):pass
class Conflict(Exception):pass
def encode(x):return json.dumps(x,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(',',':')).encode()
def digest(b):return hashlib.sha256(b).hexdigest()

class Memory:
    def __init__(self,path,create=False):
        self.db=sqlite3.connect(path if create else Path(path).resolve().as_uri()+'?mode=rw',uri=not create)
        self.db.execute('pragma synchronous=FULL')
        if create:
            self.db.executescript("""
            create table blobs(id text primary key,data blob not null);
            create table events(id text primary key,parent,branch,reason,writes);
            create table heads(branch text primary key,id);
            insert into heads values('main',null);
            create table snapshots(id text primary key,content);
            """)
        self.cache={}
        try:
            for branch,head in self.db.execute('select * from heads'):
                self.load(head)
        except Exception:
            self.close()
            raise
    def close(self):self.db.close()
    def head(self,branch='main'):
        row=self.db.execute('select id from heads where branch=?',(branch,)).fetchone()
        if row is None:raise Missing(branch)
        return row[0]
    def bytes(self,ref):
        row=self.db.execute('select data from blobs where id=?',(ref,)).fetchone()
        if not row or digest(row[0])!=ref:raise Missing(ref)
        return row[0]
    def get(self,head,name):
        refs=self.load(head)
        if name not in refs:raise Missing(name)
        return json.loads(self.bytes(refs[name]))
    def events(self,head):
        chain=[]
        while head:
            row=self.db.execute('select parent,branch,reason,writes from events where id=?',(head,)).fetchone()
            if not row:raise Missing(head)
            parent,branch,reason,writes=row
            if digest(encode([parent,branch,reason,json.loads(writes)]))!=head:raise Missing(head)
            chain.append((head,branch,reason,json.loads(writes)))
            head=parent
        return reversed(chain)
    def load(self,head,full=False):
        if not head:return {}
        if not full and head in self.cache:return self.cache[head].copy()
        refs={}
        for _,_,_,writes in self.events(head):refs.update(writes)
        if not full:
            rec=self.db.execute('select content from snapshots where id=?',(head,)).fetchone()
            if not rec or json.loads(rec[0])!=refs:raise Missing('snapshot disagrees with replay')
            self.cache[head]=refs.copy()
        return refs
    @contextmanager
    def transaction(self):
        self.db.execute('begin immediate')
        try:
            yield
            self.db.commit()
        finally:
            if self.db.in_transaction:self.db.rollback()
    def fork(self,branch,at):
        if not branch or branch=='main':raise Conflict('invalid branch')
        self.load(at)
        with self.transaction():self.db.execute('insert into heads values (?,?)',(branch,at))
    def commit(self,expected,reason,updates,branch='main',blobs=()):
        if not updates or not reason:raise ValueError('empty event')
        with self.transaction():
            if expected!=self.head(branch):raise Conflict('snapshot moved')
            refs=self.load(expected)
            for name,value in updates.items():
                if name.startswith('context/'):
                    old=self.get(expected,name) if name in refs else {}
                    if (not isinstance(value,dict) or not all(value.get(k) for k in ('project','revision','schema'))
                        or type(value.get('generation')) is not int or value['generation']<=old.get('generation',-1)):
                        raise Conflict('observation context must advance')
                if name.startswith('proofs/'):
                    old=self.get(expected,name) if name in refs else []
                    if not isinstance(value,list) or value[:len(old)]!=old:
                        raise Conflict('preserve competing observations')
                    for item in value[len(old):]:
                        if branch=='main' and item.get('origin')!='observed':
                            raise Conflict('unobserved support')
                if name.startswith('claim/') and name in refs and digest(encode(value))!=refs[name]:
                    raise Conflict('a changed requirement needs a new claim identity')
                if name.startswith('evidence/') and branch=='main':
                    if value.get('origin')=='imagined':raise Conflict('hypothesis cannot enter observed history')
                    if value.get('state')=='supported' and not value.get('artifacts'):
                        raise Conflict('missing support')
            def store(b):
                k=digest(b)
                self.db.execute('insert or ignore into blobs values(?,?)',(k,b))
                if self.bytes(k)!=b:raise Missing(k)
                return k
            for b in blobs:store(b)
            writes={name:store(encode(value)) for name,value in updates.items()}
            head=digest(encode([expected,branch,reason,writes]))
            self.db.execute('insert into events values (?,?,?,?,?)',(head,expected,branch,reason,encode(writes)))
            refs.update(writes)
            self._snapshot(head,expected,refs)
            self.db.execute('update heads set id=? where branch=?',(head,branch))
        self._committed(head,expected,refs,writes)
        return head
    def _snapshot(self,head,parent,refs):
        self.db.execute('insert into snapshots values(?,?)',(head,encode(refs)))
    def _committed(self,head,parent,refs,writes):
        self.cache[head]=refs.copy()
    def observe(self,head,claim,source,scope,values,artifacts,branch='main'):
        """Bind one producer's measured fields. Missing fields are never filled from the goal."""
        spec=self.get(head,'claim/'+claim)
        if not source or not artifacts or scope!=spec.get('scope') or not scope:
            raise Conflict('unspecified or different observation scope')
        if self.get(head,'context/'+spec['context'])!=scope:
            raise Conflict('obsolete scope')
        for ref in artifacts:self.bytes(ref)
        key='proofs/'+claim
        prior=self.get(head,key) if key in self.load(head) else []
        record=dict(owner=digest(encode([claim,spec])),source=source,scope=scope,
                    values=values,artifacts=artifacts,origin='observed' if branch=='main' else 'imagined')
        raw=encode(record)
        return self.commit(head,'record scoped observation',{key:prior+[dict(record,receipt=digest(raw))]},branch,blobs=[raw])

    def _scoped(self,head,claim,spec,branch):
        unknown=dict.fromkeys(spec['requires'],'unknown')
        scope=spec.get('scope')
        try:
            if set(spec['identity'])!=set(unknown):return unknown
            if not scope or self.get(head,'context/'+spec['context'])!=scope:
                return unknown
            records=self.get(head,'proofs/'+claim)
            votes={role:set() for role in unknown}
            complete=False
            for record in records:
                receipt=record.pop('receipt')
                if self.bytes(receipt)!=encode(record):return unknown
                if (record['owner']!=digest(encode([claim,spec])) or record['scope']!=scope
                    or not record['artifacts'] or not record['source']
                    or (branch=='main' and record['origin']!='observed')):
                    return unknown
                for ref in record['artifacts']:self.bytes(ref)
                complete |= all(record['values'].get(k) is not None for k in votes)
                for role,choices in votes.items():
                    actual=record['values'].get(role)
                    expected=spec['identity'].get(role)
                    if actual is not None and expected is not None:
                        choices.add(encode(actual)==encode(expected))
            if not complete and all(v=={True} for v in votes.values()):
                return unknown
            return {k:('disputed' if len(v)>1 else 'supported' if True in v else
                       'contradicted' if False in v else 'unknown') for k,v in votes.items()}
        except (Missing,KeyError,TypeError,AttributeError):
            return dict.fromkeys(unknown,'unavailable')

    def _archive(self,head,claim,spec,branch):
        # The v1 archive had one named save. Recheck the raw receipt against
        # that subject. No other claim may inherit its unqualified role keys.
        from receipt import observed,roles
        if claim!='save' or spec['requires']!=roles or not isinstance(spec.get('identity'),list) or len(spec['identity'])!=len(roles):
            return dict.fromkeys(spec['requires'],'unknown')
        checks={}
        receipts=set()
        for name in spec['requires']:
            try:
                entry=self.get(head,'evidence/'+name)
                for k in entry['artifacts']:self.bytes(k)
                if entry['state']=='supported' and not (branch!='main' and entry.get('origin')=='imagined'):
                    ref=entry['artifacts'][1]
                    raw=json.loads(self.bytes(ref))
                    if observed(raw,spec['identity'])['evidence/'+name]!=entry:
                        raise Missing(name)
                    receipts.add(ref)
                checks[name]=entry['state']
            except (Missing,KeyError,IndexError,ValueError,TypeError,AttributeError):checks[name]='unavailable'
        if len(receipts)>1:return dict.fromkeys(checks,'disputed')
        return checks

    def inspect(self,head,claim):
        spec=self.get(head,'claim/'+claim)
        branch=self.db.execute('select branch from events where id=?',(head,)).fetchone()[0]
        checks=(self._scoped if 'scope' in spec else self._archive)(head,claim,spec,branch)
        supported=bool(checks) and all(v=='supported' for v in checks.values())
        return dict(claim=spec,conditions=checks,branch=branch,supported=supported,
                    eligible=supported and branch=='main',permission=None)
