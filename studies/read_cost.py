"""Verify address-scoped retrieval against reconstruction on an existing tour."""
from __future__ import annotations

import random
import sys
import time

from forma.history import History, CURRENT,EVENT
from forma.paths import STATE,HOME,read,sha,key,save,component_name,require
from forma.tour import verify


def timing(fn,*args):
    start=time.perf_counter()
    x=fn(*args)
    return x, round(time.perf_counter()-start,5)


def contrast(name,fixture):
    path=STATE/"histories"/(component_name(name)+".sqlite")
    root=HOME/"build"/component_name(fixture)
    manifest=read(root/"tour.json")
    require(path.is_file()and root.is_dir(),"Missing study")
    with History(path,inherit=True) as db:
        head=manifest["audit"]["head"]
        require(db.tip==head,"Use the saved tour with its original head")
        archive=list(db.db.parents)
        rng=random.Random(920)
        queries=[(h,field)for h in rng.sample(archive,100)for field in (CURRENT,EVENT)]
        queries.extend((r["scope"]["checkpoint"],field)
                       for r in manifest["journey"]for field in (CURRENT,EVENT,"no such address"))
        rng.shuffle(queries)
        def old(h,k):
            if k not in db.db.load(h):return None
            return db.db.get(h,k)
        def responses(fn):
            return [key(fn(h,k))for h,k in queries]
        a,base=timing(responses,old)
        b,changed=timing(responses,lambda h,k:db.get(k,at=h))
        require(a==b,"Retrieval changed")
        results,seconds=timing(verify,root,db)
        report=dict(lineage=len(archive),input=head,reads=len(a),observed=key(a),
                    old_seconds=base,indexed_seconds=changed,reopen=results,
                    verify_seconds=seconds,local=sha(HOME/"forma/history.py"),
                    scope="same open connection, full reconstruction first, structural comparison across the whole archive")
        save(HOME/"results/history"/(name+".json"),report)
        print(report)


if __name__=="__main__":
    contrast(*sys.argv[1:])
