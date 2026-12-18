"""Group by problem first, then quarantine duplicate inputs across and within boundaries."""
from __future__ import annotations

import ast
from collections import Counter
import re
import sys
import warnings

from .public_data import SOURCE,REPORT,corpus,prefix,POLICY
from forma.paths import key,digest,require,sha,read,seal,canonical,save
from forma.project import parse_python

SETS=("fit","development","transfer")


def partition(problem):
    group=int(key(["natural",problem])[:8],16)%10
    return SETS[0 if group<6 else 1 if group<8 else 2]


def schedule():
    root=prefix("contest")
    groups={name:[]for name in SETS}
    with corpus("contest")as f:
        names=set(f.namelist())
        for path in sorted(names):
            bits=path.removeprefix(root).split("/")
            if len(bits)!=5 or bits[0]!="Code" or bits[2]!="Python" or bits[-1]!="faultyVersion.py":continue
            base=path.rsplit("/",1)[0]
            bucket=partition(bits[1])
            group=key(["contest",bits[1]])
            groups[bucket].append(dict(stem=base,group=group,id=key([group,bits[3]]),
                                 available=base+"/correctVersion.py"in names))
    print(seal(SOURCE/"sets.json",dict(files=groups,script=sha(__file__),source=sha(SOURCE/"contest.json"),
            protocol=sha(POLICY))))
    for name in SETS:
        items=groups[name]
        print(name,len(items),sum(t["available"]for t in items),len(set(k["group"]for k in items)))


def normalized(tree):
    # Rename user-defined symbols by first use. Preserve operators, constants and binding reuse.
    words={}
    def emit(node):
        if isinstance(node,ast.AST):
            fields=[]
            for field,v in ast.iter_fields(node):
                if field in ("id","arg","name","asname") and isinstance(v,str):
                    v="role"+str(words.setdefault(v,len(words)))
                fields.append([field,emit(v)])
            return [type(node).__name__,fields]
        if isinstance(node,list):
            return [emit(v) for v in node]
        return repr(node)
    return key(emit(tree))


def load_text(z,sample,when):
    try:
        data=z.read(sample["stem"]+"/"+when+"Version.py")
        if len(data)>65536:return None
        return data.decode("utf-8-sig").replace("\r\n","\n").replace("\r","\n")
    except (UnicodeError,KeyError):return None


def prepare():
    schedule=read(SOURCE/"sets.json")
    require(schedule["source"]==sha(SOURCE/"contest.json"),"Changed schedule")
    seen=set()
    counts={}
    with corpus("contest")as z:
        for mode in SETS:
            out=[]
            status=Counter()
            for sample in sorted(schedule["files"][mode],key=lambda q:q["id"]):
                source=load_text(z,sample,"faulty")
                digest_id=None
                tree=parse_python(source) if source else None
                if tree:
                    try:
                        digest_id=normalized(tree)
                    except (ValueError,TypeError,OverflowError,RecursionError):pass
                if not digest_id:flag="unreadable"
                elif digest_id in seen:flag="duplicate"
                elif not sample["available"]:flag="unpaired"
                else:flag="ready"
                status[flag]+=1
                if digest_id:seen.add(digest_id)
                record=dict(id=sample["id"],cluster=sample["group"],state=flag,original=digest_id)
                if flag=="ready":
                    record["source"]=source
                    if mode=="fit":
                        record["after"]=load_text(z,sample,"correct")
                out.append(record)
            stamp=seal(SOURCE/(mode+".json"),out)
            counts[mode]=dict(scheduled=len(out),counts=dict(status),problems=len({r["cluster"]for r in out}),
                              public=stamp)
            print(mode,counts[mode])
    seal(REPORT/"inventory.json",dict(assignment=sha(SOURCE/"sets.json"),partitions=counts,
       script=sha(__file__),study=sha(POLICY),scope="Only earlier programs outside fit"))


if __name__=="__main__":
    {"schedule":schedule,"prepare":prepare}[sys.argv[1]]()
