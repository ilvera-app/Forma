"""Materialize new effects and unlabelled project experience without running project code."""
from __future__ import annotations

from collections import Counter
import random
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

from .future_inputs import CHARS,REPORT,demonstration
from .revisions import git,objects
from forma.project import sensible,SKIP
from forma.paths import require,read,key,digest,sha,seal,STATE,HOME

PROTOCOL=Path(__file__).with_name("REHEARSE.md")
OUT=HOME/"results/rehearsal"
DIR=STATE/"rehearsal"
ALLOWED=set(CHARS+"*?")
FILES={".gitattributes",".npmignore",".dockerignore",".gitignore"}


def acquire(rec):
    project,revision=rec["project"],rec["at"]
    entries=git(project,"ls-tree","-rz","--full-tree",revision)
    names=set()
    files=[]
    for unit in entries.split(b"\0"):
        if not unit:continue
        meta,path=unit.split(b"\t",1)
        mode,kind,oid=meta.decode().split()
        path=path.decode("utf8","replace")
        if kind!="blob"or not mode.startswith("100")or not all(sensible(s)and s not in SKIP for s in path.split("/")):
            continue
        label=path.rsplit("/",1)[-1]
        if label in FILES:
            files.append((path,oid))
        elif len(label)<=64 and set(label)<=set(CHARS):
            names.add(label)
    links={}
    rules=[]
    skipped=Counter()
    with objects(project)as get:
        for path,oid in files:
            raw=get(oid)
            if raw is None:
                skipped["unreadable"]+=1
                continue
            links[path]=digest(raw)
            for i,text in enumerate(raw.decode("utf8","replace").splitlines(),1):
                line=text.strip()
                if not line or line.startswith("#"):
                    skipped["comment"]+=1
                    continue
                pat=line.split()[0]if path.endswith(".gitattributes")else line
                if not set(pat)<=ALLOWED:
                    skipped["syntax"]+=1
                elif not 2<=len(pat)<=24:skipped["length"]+=1
                elif not set(pat)&set("*?"):skipped["no wildcard"]+=1
                else:
                    rules.append(dict(pattern=pat,path=path,line=i,project=project,at=revision))
    names=sorted(names)
    random.Random(int(key(project)[:8],16)).shuffle(names)
    pin=seal(DIR/"observations"/(project+".json"),names[:1536])
    return dict(project=project,pins=links,at=revision,names=pin,visible=len(names),
                excluded=dict(skipped),viable=len(rules)),rules


def collect():
    original=read(REPORT/"manifest.json")
    with ThreadPoolExecutor(max_workers=3)as workers:
        archives=list(workers.map(acquire,original["inventory"]))
    seen={t["pattern"]for t in original["targets"]}
    inventory=[]
    items=[]
    for status,samples in archives:
        choices=sorted(samples,key=lambda k:key([k["pattern"],k["project"]]))
        total=0
        for row in choices:
            pattern=row["pattern"]
            if pattern in seen:
                status["excluded"]["duplicate"]=status["excluded"].get("duplicate",0)+1
                continue
            if total>=4:
                status["excluded"]["limit"]=status["excluded"].get("limit",0)+1
                continue
            seen.add(pattern)
            row["uid"]=key(row)
            row["seed"]=int(key(["unseen",len(items)])[:8],16)
            row["accepted"]=demonstration(row)
            items.append(row)
            total+=1
        status["selected"]=total
        inventory.append(status)
    seal(OUT/"manifest.json",dict(inventory=inventory,targets=items,labels=CHARS,
         selection=sha(__file__),contract=sha(PROTOCOL),parent=sha(REPORT/"manifest.json"),cost=12000))
    print(len(items),"new targets",sum(x["selected"]>0 for x in inventory),"projects")


if __name__=="__main__":
    collect()
