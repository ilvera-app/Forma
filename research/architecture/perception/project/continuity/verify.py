"""Trusted evaluator. A result is valid only for this manifest and locked snapshot."""
from pathlib import Path
import sqlite3,hashlib,json

def encode(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def sha(data):return hashlib.sha256(data).hexdigest()
def files(root):
    return {p.relative_to(root).as_posix():p.read_bytes() for p in root.rglob('*')
            if p.is_file() and '__pycache__' not in p.parts and '.pytest_cache' not in p.parts}
def manifest(root):return {k:sha(v) for k,v in files(root).items()}
def revision(root):return sha(encode(manifest(root)).encode())
def read(db):
    return {i:(title,body) for i,title,body in db.execute('select id,title,body from post')}
def setup(db):
    db.executescript("""
    CREATE TABLE origin AS SELECT id,title,body FROM post;
    CREATE TABLE journal(seq INTEGER PRIMARY KEY,rev,ident,ot,ob,nt,nb);
    CREATE TABLE mirror(seq INTEGER PRIMARY KEY,rev,ident,ot,ob,nt,nb);
    CREATE TABLE head(n INTEGER NOT NULL);
    INSERT INTO head VALUES(0);
    CREATE TRIGGER log_change AFTER UPDATE ON post BEGIN
        UPDATE head SET n=n+1;
        INSERT INTO journal SELECT n,source_rev(),new.id,old.title,old.body,new.title,new.body FROM head;
        INSERT INTO mirror SELECT n,source_rev(),new.id,old.title,old.body,new.title,new.body FROM head;
        SELECT CASE WHEN (SELECT COUNT(*) FROM journal WHERE seq=(SELECT n FROM head))!=1
          OR (SELECT COUNT(*) FROM mirror WHERE seq=(SELECT n FROM head))!=1
          THEN RAISE(ABORT,'evidence unavailable') END;
    END;
    """)
def verified(state,actual):
    # Strict structural equality with the authoritative row projection.
    return type(state)==dict and all(type(i)==int and type(v)==tuple and
        len(v)==2 and all(type(s)==str for s in v) for i,v in state.items()) and state==actual

def validate(db,requests,root,version,proposal=None,*,anchor):
    # Requests are externally retained successful operations, ordered by this harness.
    db.execute('begin immediate')
    try:
        if revision(root)!=version:return 'STALE'
        n=db.execute('select n from head').fetchone()[0]
        if n!=len(requests):return 'GAP'
        from anchor import commitment
        if not anchor or commitment(requests.initial,list(requests))!=anchor:return 'UNATTESTED'
        actual=read(db)
        if proposal is not None and not verified(proposal,actual):return 'DISAGREE'
        state={i:(t,b) for i,t,b in db.execute('select * from origin')}
        if state!=requests.initial:return 'ORIGIN'
        events=[]
        for table in ('journal','mirror'):
            events.append(dict((seq,tuple(rest)) for seq,*rest in db.execute('select * from '+table)))
        repairs=[]
        if any(set(c)-set(range(1,n+1)) for c in events):return 'EXTRA'
        for j,(rev,i,t,b) in enumerate(requests,1):
            if i not in state:return 'UNKNOWN'
            expected=(rev,i,*state[i],t,b)
            if not any(c.get(j)==expected for c in events):return 'NO_WITNESS'
            for table,c in zip(('journal','mirror'),events):
                if c.get(j)!=expected:repairs.append((table,(j,*expected)))
            state[i]=(t,b)
        if not verified(state,actual):return 'DIVERGED'
        for table,row in repairs:
            db.execute('insert or replace into '+table+' values (?,?,?,?,?,?,?)',row)
        if revision(root)!=version:return 'STALE'
        db.commit()
        return 'RECOVERED' if repairs else 'VERIFIED'
    finally:
        if db.in_transaction:db.rollback()
class Evidence(list):
    def __init__(self,initial,ops=()):
        super().__init__(ops)
        self.initial=initial
