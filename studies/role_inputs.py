from __future__ import annotations

from pathlib import Path
import random
from collections import Counter
import fnmatch
from concurrent.futures import ThreadPoolExecutor

from .fresh_patterns import FILES,OUT
from .future_inputs import REPORT,CHARS
from .revisions import git,objects
from forma.project import sensible,SKIP
from forma.paths import require,read,key,digest,sha,seal,STATE,HOME

PROTOCOL=Path(__file__).with_name("ROLES.md")
DEST=HOME/"results/roles"
ROOT=STATE/"roles"
LETTERS=CHARS+"/"


def extract(rec):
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
        if label in FILES or label==".editorconfig":
            files.append((path,oid))
        elif len(path)<=64 and set(path)<=set(LETTERS):
            names.add(path)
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
                if path.endswith(".editorconfig"):
                    if not (line.startswith("[")and line.endswith("]")):
                        skipped["property"]+=1
                        continue
                    pat=line[1:-1]
                if not set(pat)<=set(LETTERS+"*?"):skipped["syntax"]+=1
                elif not 2<=len(pat)<=32:skipped["length"]+=1
                elif "/"not in pat or not set(pat)&set("*?"):skipped["syntax omitted"]+=1
                else:
                    rules.append(dict(pattern=pat,path=path,line=i,project=project,at=revision))
    names=sorted(names)
    random.Random(int(key(project)[:8],16)).shuffle(names)
    pin=seal(ROOT/"paths"/(project+".json"),names[:1536])
    return dict(project=project,pins=links,at=revision,names=pin,visible=len(names),
                excluded=dict(skipped),viable=len(rules)),rules


def collect():
    previous=[read(p/"manifest.json")for p in (REPORT,OUT)]
    with ThreadPoolExecutor(max_workers=3)as workers:
        archives=list(workers.map(extract,previous[0]["inventory"]))
    seen={t["pattern"]for m in previous for t in m["targets"]}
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
            row["seed"]=int(key(["additional",len(items)])[:8],16)
            rng=random.Random(row["seed"]+2451)
            row["accepted"]="".join(rng.choice(LETTERS)if c=="?"else
                    "".join(rng.choices(LETTERS,k=rng.randint(1,4)))if c=="*"else c for c in pattern)
            require(fnmatch.fnmatchcase(row["accepted"],pattern),"Missing effect")
            items.append(row)
            total+=1
        status["selected"]=total
        inventory.append(status)
    seal(DEST/"manifest.json",dict(inventory=inventory,targets=items,labels=LETTERS,
         selection=sha(__file__),contract=sha(PROTOCOL),parents=[sha(p/"manifest.json")for p in (REPORT,OUT)]))
    print(len(items),"new targets",sum(x["selected"]>0 for x in inventory),"projects")


if __name__=="__main__":
    collect()
