"""A content addressed, read-only view over pre-edit source. No checkout or post-edit membership."""
from __future__ import annotations

import hashlib
from pathlib import Path
import json
import sqlite3
import time
import sys
import zlib

from .revisions import git,objects
from .migrations import SUITE,suitable,data
from forma.paths import key,require,save,read,sha,seal,canonical,digest

PATH=SUITE/"maps.sqlite"
FILE_CAP=220000
MAP_CAP=18000
BYTES=96*1024**2


def build(group):
    start=time.monotonic()
    db=sqlite3.connect(PATH)
    db.execute("pragma synchronous=normal")
    db.execute("create table if not exists sources (oid text primary key, bytes integer, raw blob)")
    db.execute("create table if not exists records (uid text primary key, items blob, checksum text)")
    known={id:size for id,size in db.execute("select oid,bytes from sources")}
    summary=[]
    for i,task in enumerate(data(group)):
        p=task["project"]
        old=db.execute("select items,checksum from records where uid=?",(task["uid"],)).fetchone()
        if old:
            require(digest(old[0])==old[1],"Changed cache")
            summary.append(json.loads(zlib.decompress(old[0]))["summary"])
            continue
        tree=git(p,"ls-tree","-rz","--full-tree",task["base"])
        paths={}
        size=0
        skipped=0
        scope=0
        with objects(p)as get:
            with db:
                for line in tree.split(b"\0"):
                    if not line:
                        continue
                    meta,name=line.split(b"\t",1)
                    path=name.decode("utf8","replace")
                    mode,kind,oid=meta.decode().split()
                    if (not path.endswith("."+task["language"]) or not mode.startswith("100")
                         or kind!="blob" or not suitable(path)):
                        continue
                    scope+=1
                    if size>=BYTES or len(paths)>=MAP_CAP:
                        skipped+=1
                        continue
                    if oid not in known:
                        raw=get(oid,FILE_CAP)
                        if raw and b"\0"not in raw:
                            try:
                                raw.decode("utf8")
                            except UnicodeDecodeError:
                                raw=None
                        else:
                            raw=None
                        known[oid]=len(raw)if raw else 0
                        db.execute("insert into sources values (?,?,?)",(oid,known[oid],zlib.compress(raw,1)if raw else None))
                    if known[oid]<=0 or known[oid]+size>BYTES:
                        skipped+=1
                        continue
                    paths[path]=oid
                    size+=known[oid]
                doc=dict(uid=task["uid"],project=p,language=task["language"],base=task["base"],
                         listing=digest(tree),included=len(paths),omitted=skipped,considered=scope,size=size)
                b=zlib.compress(canonical(dict(summary=doc,files=paths)),1)
                db.execute("insert into records values(?,?,?)",(task["uid"],b,digest(b)))
                summary.append(doc)
        if (i+1)%12==0:
            print(group,i+1,len(known),round(time.monotonic()-start,1),flush=True)
    db.close()
    seal(SUITE/f"{group}-sources.json",dict(summary=summary,script=sha(__file__)))
    print(group,len(summary),sum(r["included"]for r in summary),sum(r["size"]for r in summary),flush=True)


class Cache:
    def __init__(self):
        self.db=sqlite3.connect(PATH.resolve().as_uri()+"?mode=ro",uri=True)

    def close(self):
        self.db.close()

    def files(self,task):
        row=self.db.execute("select items,checksum from records where uid=?",(task["uid"],)).fetchone()
        require(row and digest(row[0])==row[1],"Missing cached source")
        record=json.loads(zlib.decompress(row[0]))
        require(record["summary"]["base"]==task["base"],"Different snapshot")
        return record["files"]

    def text(self,oid):
        row=self.db.execute("select raw from sources where oid=?",(oid,)).fetchone()
        require(row and row[0],"Missing referenced bytes")
        raw=zlib.decompress(row[0])
        require(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==oid,"Body mismatch")
        return raw.decode("utf8")

    def snapshot(self,task):
        for path,oid in self.files(task).items():
            yield path,self.text(oid)


if __name__=="__main__":
    for group in sys.argv[1:] or ("development","transfer","foreign"):
        build(group)
