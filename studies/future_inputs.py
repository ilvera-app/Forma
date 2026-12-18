"""Read bare object stores only. Wildcards are inert bytes, never commands."""
from __future__ import annotations

from collections import Counter
import fnmatch
import string
import re
import random
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from .revisions import git,objects,DIRECTORY,GITID
from forma.paths import HOME,STATE,seal,sha,key,require,read,digest
from forma import dynamics

PROTOCOL=Path(__file__).with_name("FUTURES.md")
OUTPUT=STATE/"sequences"
REPORT=HOME/"results"/"futures"
CHARS=string.ascii_letters+string.digits+"._-"
BUDGET=12000


def source(project):
    newest=git(project,"rev-list","--all","--max-count=1").decode().strip()
    require(re.fullmatch(GITID,newest),"Missing base revision")
    entries=git(project,"ls-tree","-z",newest,"--",".gitignore",".gitattributes")
    counts=Counter()
    pins={}
    samples=[]
    with objects(project)as get:
        for unit in entries.split(b"\0"):
            if not unit:continue
            meta,path=unit.split(b"\t",1)
            mode,kind,oid=meta.decode().split()
            path=path.decode()
            if kind!="blob" or not mode.startswith("100"):continue
            raw=get(oid)
            if raw is None:
                counts["unreadable"]+=1
                continue
            pins[path]=digest(raw)
            for i,text in enumerate(raw.decode("utf8","replace").splitlines(),1):
                line=text.strip()
                if not line or line.startswith("#"):
                    counts["comment"]+=1
                    continue
                pattern=line.split()[0]if path==".gitattributes"else line
                if not set(pattern)<=set(CHARS+"*?"):
                    counts["syntax"]+=1
                elif not 2<=len(pattern)<=14:
                    counts["length"]+=1
                elif not set(pattern)&set("*?")or not (set(pattern)-set("*?")):
                    counts["missing"]+=1
                else:
                    samples.append(dict(pattern=pattern,path=path,line=i,project=project,at=newest))
    return dict(project=project,pins=pins,at=newest,excluded=dict(counts),viable=len(samples)),samples


def demonstration(item):
    rng=random.Random(item["seed"]+2451)
    example="".join(rng.choice(CHARS)if c=="?"else
                    "".join(rng.choices(CHARS,k=rng.randint(1,4)))if c=="*"else c for c in item["pattern"])
    require(fnmatch.fnmatchcase(example,item["pattern"]),"Unknown demonstration")
    return example


def collect():
    projects=[p.stem for p in sorted(DIRECTORY.glob("*.git"))if p.is_dir()]
    saved=read(HOME/"results/durable/inputs.json")
    require(saved["files"]["dynamics"]==sha(dynamics.__file__),"Changed shared learner")
    with ThreadPoolExecutor(max_workers=3)as workers:
        archives=list(workers.map(source,projects))
    seen=set()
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
            row["seed"]=int(key(["permutation",len(items)])[:8],16)
            row["accepted"]=demonstration(row)
            items.append(row)
            total+=1
        status["selected"]=total
        inventory.append(status)
    seal(REPORT/"manifest.json",dict(inventory=inventory,targets=items,labels=CHARS,
         selection=sha(__file__),contract=sha(PROTOCOL),learner=sha(dynamics.__file__),cost=BUDGET))
    print("Selected",len(items),"from",sum(t["selected"]>0 for t in inventory),"of",len(projects),"projects")


if __name__=="__main__":
    collect()
