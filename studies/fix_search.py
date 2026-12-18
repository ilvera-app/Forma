"""Precommitted repair predictions. No reserved outcome file is opened here."""
from __future__ import annotations

import ast
from collections import Counter
import math
import time,sys
from pathlib import Path
import numpy as np

from .fix_inputs import REPORT,PROTOCOL,BASE,POOL
from forma import assay,lab
from forma.probe import Interface
from forma.paths import read,key,digest,require,sha,seal,atomic,canonical,HOME,MODELS

POLICY=Path(__file__).with_name("FIX_POLICY.md")
JOBS=4


def version():
    modules=["assay","failure","amend","repair","lab","families","mind","project","python_edge","probe",
             "concepts","requirements","targets","paths","evidence","inquiry","measure","reason"]
    return dict(code={p:sha(HOME/"forma"/(p+".py"))for p in modules},script=sha(__file__),
        models={p:sha(MODELS/p)for p in ("denoise.npz","consequences.npz","families.json")},
        budget=64,calls=6,methods=dict(assay.POLICIES),data=sha(REPORT/"inventory.json"),
        specification=sha(PROTOCOL),policy=sha(POLICY),development=sha(HOME/"results/cause/development.json"))


def support(source):
    tree=ast.parse(source)
    in_use={a.name if not a.asname else a.asname for n in tree.body if isinstance(n,ast.ImportFrom)
            and n.module=="typing"for a in n.names}
    if not in_use:return source,False
    tree.body=[n for n in tree.body if not (isinstance(n,ast.ImportFrom)and n.module=="typing")]
    for n in ast.walk(tree):
        if isinstance(n,ast.arg):n.annotation=None
        if isinstance(n,ast.FunctionDef):n.returns=None
    require(not any(isinstance(v,ast.Name)and v.id in in_use for v in ast.walk(tree)),"Runtime needs typing")
    return ast.unparse(tree)+"\n",True


def exposure():
    manifest=read(REPORT/"inventory.json")
    data=read(POOL/"manifest.json")
    require(manifest["inputs"]==sha(BASE/"visible.json") and manifest["agreement"]==sha(PROTOCOL)
            and manifest["measurement"]==sha(POOL/"manifest.json") and
            data["files"]["observations"]==sha(POOL/"observed.json"),"Changed public interface")
    return read(BASE/"visible.json"),read(POOL/"observed.json")


def generate(task,owner):
    source,adapted=support(task["source"])
    report=dict(public=key(task),id=task["id"],normalized=adapted,observed_source=digest(source.encode()))
    def reader():
        return Interface(task["id"],task["queries"],owner["values"],owner["record"])
    try:
        answer=assay.challenge(source,task["entry"],task["exposed"],available=task["queries"],reader=reader)
        require(answer["source"]==report["observed_source"],"Program changed")
    except (ValueError,SyntaxError,RecursionError,OverflowError,TypeError)as e:
        return dict(report,failed=type(e).__name__,reason=str(e)[:200],choice={})
    return dict(report,**answer)


def run(shard):
    require(0<=shard<JOBS,"Unknown part")
    profile=version()
    lock=seal(REPORT/f"policy-{shard}.json",profile)
    public,oracle=exposure()
    records=[]
    started=time.perf_counter()
    for i,task in enumerate(public[shard::JOBS]):
        ident=task["id"]
        f=BASE/"proposals"/(str(task["index"])+".json")
        if not f.exists():
            result=generate(task,oracle[ident])
            atomic(f,canonical(dict(result,lock=lock)))
        row=read(f)
        require(row["public"]==key(task)and row["lock"]==lock and row["id"]==ident,"Altered prediction")
        records.append(dict(id=ident,pin=sha(f)))
        if i%5==0:print("predictions",shard,i+1,round(time.perf_counter()-started,1),flush=True)
    require(profile==version(),"Model revision during assessment")
    seal(REPORT/f"part-{shard}.json",dict(files=records,settings=lock))
    print("sealed",shard,len(records),flush=True)


def commit():
    tasks,_=exposure()
    files={}
    for i in range(JOBS):
        pin=read(REPORT/f"part-{i}.json")
        require(pin["settings"]==key(version()),"Different profile")
        for t in pin["files"]:
            require(t["id"]not in files,"Duplicate decision")
            files[t["id"]]=t["pin"]
    require(len(files)==len(tasks),"Missing tasks")
    marks=Counter()
    for t in tasks:
        f=BASE/"proposals"/(str(t["index"])+".json")
        require(files[t["id"]]==sha(f),"Altered proposal")
        data=read(f)
        marks[data.get("reason","processed")]+=1
    seal(REPORT/"sealed.json",dict(files=files,profile=version(),coverage=dict(marks)))
    print("committed",len(files),marks,flush=True)


if __name__=="__main__":
    if sys.argv[1]=="commit":commit()
    else:run(int(sys.argv[1]))
