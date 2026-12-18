"""Split the isolated historical modifications before fitting a second build."""
from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
import sys
import re
from .revisions import SPLIT,OUTPUT,objects
from forma.paths import read,key,digest,require,seal,atomic,sha,STATE,HOME
from forma.project import parse_python


def revision_rows(project):
    changes=read(OUTPUT/f"{project}.json")["changes"]
    with objects(project)as get:
        for r in changes:
            text=get(r["before"]).decode()
            after=get(r["after"]).decode()
            fields=get(r["rev"]).split(b"\n\n",1)
            message=fields[-1].decode("utf8","replace").strip()
            # First paragraph only. This is a retrospective description, not a contemporaneous issue.
            brief=" ".join(message.split("\n\n")[0].split())[:420]
            k=r["line"]-1
            base=text.splitlines()
            final=after.splitlines()
            require(len(base)==len(final) and [i for i in range(len(base))if base[i]!=final[i]]==[k],
                   "Not the recorded change")
            identity=key([project,r["rev"],r["path"],r["line"]])
            b=OUTPUT/"source"/(r["before"]+".py.txt")
            if not b.exists():
                atomic(b,text.encode())
            require(sha(b)==digest(text.encode()),"Source collision")
            public=dict(project=project,uid=identity,request=brief,base=r["parent"],
                   file=r["path"],symbol=r["name"],line=r["line"],start=r["start"],end=r["end"],
                   before=r["before"],source=sha(b))
            hidden=dict(uid=identity,reference=final[k],later=r["after"],actual=r["rev"],
                        evidence_id=r["id"],cluster=key([base[k].strip(),final[k].strip()]))
            yield public,hidden


def separate():
    records={}
    splitids=set()
    pairs=set()
    overview={}
    for part,projects in SPLIT.items():
        public,truth=[],[]
        for project in projects:
            for a,b in revision_rows(project):
                require(a["uid"]not in splitids,"Task appears twice")
                splitids.add(a["uid"])
                public.append(a)
                truth.append(b)
        overlap=sum(r["cluster"] in pairs for r in truth)
        pairs.update(r["cluster"]for r in truth)
        src=OUTPUT/f"{part}-tasks.json"
        final=OUTPUT/"answers"/f"{part}.json"
        seal(src,public)
        seal(final,truth)
        records[part]=dict(sources=sha(src),answer=sha(final),rows=len(public),earlier_exact_changes=overlap,
              projects=dict(Counter(r["project"]for r in public)),commits=len({r["actual"]for r in truth}))
        print(part,records[part],flush=True)
    seal(OUTPUT/"inventory.json",dict(files=records,partition=sha(__file__),sample=sha(Path(__file__).with_name("revisions.py"))))


def cases(part,*,grader=False):
    pin=read(OUTPUT/"inventory.json")["files"][part]
    src=OUTPUT/f"{part}-tasks.json"
    require(sha(src)==pin["sources"],"Input mismatch")
    rows=read(src)
    if grader:
        final=OUTPUT/"answers"/f"{part}.json"
        require(sha(final)==pin["answer"],"Mismatched labels")
        answers=read(final)
    for i,r in enumerate(rows):
        p=OUTPUT/"source"/(r["before"]+".py.txt")
        text=p.read_bytes()
        require(digest(text)==r["source"],"Changed observation")
        if grader:
            require(answers[i]["uid"]==r["uid"],"Mismatched source order")
            yield r,text.decode(),answers[i]
        else:
            yield r,text.decode()


if __name__=="__main__":
    separate()
