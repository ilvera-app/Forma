"""Verify one committed snapshot with both evidence stores locked."""
from collections import namedtuple
import sqlite3,sys
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import live
from verify import revision,read
Result=namedtuple('Result','status seq current',defaults=(None,None))

def decide(log,db,root,rev,token,*,during=None,interrupt=False):
    try:
        db.execute('begin immediate')
        log.execute('begin immediate')
        if during:during()
        if revision(root)!=rev:return Result('STALE')
        initial={i:(a,b) for i,a,b in log.execute('select * from origin')}
        state={i:(a,b) for i,a,b in db.execute('select * from origin')}
        if initial!=state:return Result('ORIGIN')
        n=db.execute('select n from head').fetchone()[0]
        ack=dict(db.execute('select * from ack'))
        seals={j:(nonce,i,t,b) for j,nonce,i,t,b in db.execute('select * from seals')}
        if set(seals)!=set(range(1,n+1)):return Result('MISSING_SEAL')
        if {j:s[0] for j,s in seals.items()}!=ack:return Result('CONFLICT')
        prior=dict(log.execute('select * from confirmed'))
        if any(ack.get(j)!=v for j,v in prior.items()):return Result('CONFLICT')
        recorded={key:(v,i,t,b) for key,v,i,t,b in log.execute('select token,rev,key,title,body from issued')}
        streams=[{j:tuple(data) for j,*data in db.execute('select * from '+name)} for name in ('journal','mirror')]
        if any(set(c)-set(ack) for c in streams):return Result('EXTRA')
        hit=None
        latest={}
        for j in range(1,n+1):
            nonce,i,t,b=seals[j]
            if recorded.get(nonce)!=(rev,i,t,b) or i not in state:return Result('INTENT_CONFLICT')
            target=(rev,i,*state[i],t,b)
            if all(c.get(j)!=target for c in streams):return Result('NO_WITNESS')
            if any(j in c and c[j]!=target for c in streams):return Result('CONFLICT')
            state[i]=(t,b)
            latest[i]=j
            if nonce==token:hit=(i,j)
        if state!=read(db):return Result('DIVERGED')
        if revision(root)!=rev:return Result('STALE')
        log.executemany('insert or ignore into confirmed values(?,?)',ack.items())
        if interrupt:
            import os
            os._exit(63)
        log.commit()
        if not hit:return Result('UNCONFIRMED')
        i,j=hit
        return Result('VERIFIED',j,latest[i]==j)
    except sqlite3.OperationalError as exc:
        if getattr(exc,'sqlite_errorcode',None) in (sqlite3.SQLITE_BUSY,sqlite3.SQLITE_LOCKED):
            return Result('BUSY')
        raise
    finally:
        if log.in_transaction:log.rollback()
        if db.in_transaction:db.rollback()
