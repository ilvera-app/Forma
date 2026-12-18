"""Controlled retry exercise over two real SQLite connections. No persistent user database.

Inputs, effects and goals supplied by this adapter are separate from discoveries
in dynamics.py. The writer is private. A reader sees committed data only.
"""
from __future__ import annotations

from contextlib import contextmanager,closing
from pathlib import Path
import tempfile
import sqlite3

from .dynamics import Need
from .paths import key,sha,STATE,require

SEND,READ,QUEUE,LOCAL,CANCEL,MISSED,SILENT,FLUSH=range(8)
EMPTY,ONE,MANY,SAVED,PENDING,DROPPED,IDLE=range(7)
ACTIONS=("send","read committed","stage locally","read local","discard local",
         "request lost","reply lost after commit","commit staged")
MESSAGES=("absent","one copy","duplicates","acknowledged","queued","timeout","idle")
BRIEF="After a timeout, ensure that exactly one copy is committed and that we have confirmation."
OFFLINE="Keep one local draft. Do not publish it."
VERSIONS=("ordinary","unique")


@contextmanager
def sandbox(version, *, payload=None):
    """Run on a fresh throwaway WAL file. No caller path or SQL input is accepted."""
    require(version in VERSIONS,"Unknown database variant")
    ddl="CREATE TABLE copies(k INTEGER"+(" UNIQUE"if version=="unique"else "")+")"
    require(payload is None or (type(payload)is int and -2**63<=payload<2**63),"Integer receipt required")
    if payload is not None:
        ddl=ddl[:-1]+", cents INTEGER NOT NULL)"
    write=("INSERT OR IGNORE INTO copies(k) VALUES (19)"if payload is None else
           "INSERT OR IGNORE INTO copies(k, cents) VALUES (19, ?)")
    args=()if payload is None else (payload,)
    read="SELECT COUNT(*) FROM copies"
    identity=key([sqlite3.sqlite_version,ddl,write,read,args,sha(__file__)])
    with tempfile.TemporaryDirectory(prefix="episode-",dir=STATE)as d:
        path=Path(d)/"exercise.sqlite"
        with closing(sqlite3.connect(path,isolation_level=None))as writer, \
                closing(sqlite3.connect(path,isolation_level=None))as observer:
            require(writer.execute("PRAGMA journal_mode=WAL").fetchone()[0]=="wal","No isolated reader")
            writer.execute("PRAGMA synchronous=OFF") # Throwaway experiment only, no crash guarantee.
            observer.execute("PRAGMA query_only=ON")
            writer.execute(ddl)
            def count(db):
                return db.execute(read).fetchone()[0]
            def run(trace,details=False):
                writer.rollback()
                writer.execute("DELETE FROM copies")
                reply=IDLE
                for a in trace:
                    if a==SEND or a==SILENT:
                        writer.execute(write,args)
                        writer.commit()
                        reply=SAVED if a==SEND else DROPPED
                    elif a==READ:
                        reply=min(2,count(observer))
                    elif a==LOCAL:
                        reply=min(2,count(writer))
                    elif a==MISSED:
                        reply=DROPPED
                    elif a==QUEUE:
                        if not writer.in_transaction:
                            writer.execute("BEGIN")
                        writer.execute(write,args)
                        reply=PENDING
                    elif a==CANCEL:
                        writer.rollback()
                        reply=IDLE
                    elif a==FLUSH:
                        writer.commit()
                        reply=min(2,count(observer))
                    else:
                        raise ValueError("No such event")
                if details:
                    receipts={}if payload is None else dict(cents=[r[0]for r in observer.execute(
                                "SELECT cents FROM copies ORDER BY rowid")])
                    return dict(visible=MESSAGES[reply],local=count(writer),committed=count(observer),
                                pending=writer.in_transaction,trace=[ACTIONS[a]for a in trace],**receipts)
                return reply
            yield identity,run


def goals(mode):
    single=Need("one committed copy",(READ,),(ONE,))
    safe=(Need("no duplicates",(READ,),(MANY,),False),)
    receipt=Need("one copy visibly confirmed",(),(ONE,SAVED))
    if mode=="confirmed":
        return dict(request=BRIEF,starts=((MISSED,),(SILENT,)),requirements=(single,receipt),
                    throughout=safe,allowed=(SEND,READ),limit=3)
    if mode=="without-read":
        return dict(request=BRIEF+" Do not read the shared state.",starts=((MISSED,),(SILENT,)),
                    requirements=(single,receipt),throughout=safe,allowed=(SEND,),limit=3)
    if mode=="offline":
        return dict(request=OFFLINE,starts=((),),requirements=(Need("one local draft",(LOCAL,),(ONE,)),
                    Need("draft is marked pending",(),(PENDING,))),throughout=(Need("not committed",(READ,),
                    (EMPTY,)),),allowed=(QUEUE,CANCEL,LOCAL),limit=3)
    if mode=="publish":
        return dict(request="Publish one copy and confirm.",starts=((),),requirements=(single,receipt),
                    throughout=safe,allowed=(QUEUE,CANCEL,LOCAL,SEND,READ),limit=3)
    raise ValueError("Unknown request in controlled application")


def readable(plan,actions=ACTIONS,messages=MESSAGES):
    if plan is None:return "no verified plan"
    if plan["stop"]:return "stop"
    edges=[]
    for y,child in plan["after"].items():
        edges.append(messages[int(y)]+" → "+readable(child,actions,messages))
    return actions[plan["action"]]+" ["+", ".join(edges)+"]"
