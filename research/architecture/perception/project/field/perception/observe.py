"""Collect observations of a pinned Flaskr process in a controlled workspace."""
from pathlib import Path
from collections import Counter
import os,sys,hashlib,json,sqlite3,contextlib,builtins
from unittest.mock import patch
from flask import Flask
import flask.config

def digest(data):return hashlib.sha256(data).hexdigest()
def dumps(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def revision(rows):return digest(dumps(sorted((k,digest(v)) for k,v in rows.items())))
def resources(db):return dict(db.execute('select name,content from inputs'))
def query(db,q):
    cursor=db.execute(q)
    return digest(dumps([[x[0] for x in cursor.description],cursor.fetchall()]))
def state(db,key):
    mode,name=key.split('|',1)
    if mode=='query':return query(db,name)
    if mode=='listing':
        prefix=name+'/'
        return sorted({p[len(prefix):].split('/')[0] for p in resources(db) if p.startswith(prefix)})
    row=db.execute('select content from inputs where name=?',(name,)).fetchone()
    if mode=='exists':return bool(row)
    return digest(row[0]) if row else None

class Observe:
    def __init__(self,root):
        self.root=os.path.normcase(os.path.abspath(root))+os.sep
        self.keys=set()
        self.unsupported=set()
    def first_party(self):
        frame=sys._getframe(1)
        while frame:
            module=frame.f_globals.get('__name__','')
            if module not in {__name__,'os','ntpath','pathlib','io','_collections_abc','collections.abc','genericpath'}:
                return frame.f_code.co_filename.lower().startswith(self.root)
            frame=frame.f_back
        return False
    def file(self,p,kind):
        if not isinstance(p,(str,bytes,os.PathLike)):return
        path=os.path.abspath(os.fsdecode(p))
        if os.path.normcase(path)==self.root.rstrip(os.sep) and kind=='exists':return
        if os.path.normcase(path).startswith(self.root):
            name=path[len(self.root):].replace(os.sep,'/')
            if '__pycache__' not in name and not name.endswith('.pyc'):
                self.keys.add(kind+'|'+name)
        elif self.first_party():
            self.unsupported.add('external filesystem')
    def trace(self,frame,event,arg):
        if event=='call' and frame.f_code.co_filename.lower().startswith(self.root):
            self.file(frame.f_code.co_filename,'file')
    def sql(self,q):
        if q.lstrip().upper().startswith('SELECT '):self.keys.add('query|'+q)
        else:self.unsupported.add('unsupported SQL')
    @contextlib.contextmanager
    def capture(self):
        stat=os.stat
        native_checks={name:getattr(os.path,name) for name in ('isfile','isdir','exists','lexists')}
        def probe(fn):
            def invoke(path):
                self.file(path,'exists')
                return fn(path)
            return invoke
        import_module=builtins.__import__
        def track_import(name,globals=None,locals=None,fromlist=(),level=0):
            caller=(globals or {}).get('__file__','')
            if isinstance(caller,str) and caller.lower().startswith(self.root) and not level:
                package=name.split('.')[0]
                if package not in {'flask','flaskr','werkzeug','os','pathlib','sqlite3','datetime','click','functools','jinja2'}:
                    self.unsupported.add('unapproved runtime module '+package)
            return import_module(name,globals,locals,fromlist,level)
        envtype=type(os.environ)
        getter=envtype.__getitem__
        def watchstat(p,*a,**kw):
            self.file(p,'exists')
            return stat(p,*a,**kw)
        def watchenv(obj,k):
            if isinstance(k,str) and k.startswith('FORMA_TEST_'):self.keys.add('setting|@'+k)
            elif self.first_party():self.unsupported.add('ambient environment')
            return getter(obj,k)
        global active
        assert active is None
        with contextlib.ExitStack() as stack:
            for name,fn in native_checks.items():
                stack.enter_context(patch.object(os.path,name,probe(fn)))
            stack.enter_context(patch.object(builtins,'__import__',track_import))
            stack.enter_context(patch.object(os,'stat',watchstat))
            stack.enter_context(patch.object(envtype,'__getitem__',watchenv))
            active=self
            prior=sys.getprofile()
            sys.setprofile(self.trace)
            try:yield
            finally:
                sys.setprofile(prior)
                active=None

active=None
def audit(event,args):
    if active is None:return
    if event=='open':active.file(args[0],'file')
    if event in ('os.listdir','os.scandir'):active.file(args[0],'listing')
sys.addaudithook(audit)

def check(db,plan):
    if plan['unsupported']:return 'unknown',plan['unsupported']
    differences=[]
    for key,old in plan['reads'].items():
        try:
            if state(db,key)!=old:differences.append(key)
        except sqlite3.Error:
            return 'unknown',['query unavailable']
    return ('review',differences) if differences else ('saved',[])

def publish(db,plan,hook=None):
    # Inputs and output share this transaction. The plan is internal trusted data.
    db.execute('BEGIN IMMEDIATE')
    try:
        verdict,why=check(db,plan)
        if hook:hook()
        if verdict=='saved':
            db.execute('insert into previews(route,status,body) values(?,?,?)',(plan['route'],plan['status'],plan['body']))
        db.commit()
        return verdict,why
    finally:
        if db.in_transaction:db.rollback()

