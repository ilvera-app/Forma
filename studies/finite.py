"""Independent finite black-box comparison, with a direct-source baseline.

Use actual archived source bodies only. Collect a projected test table from
the source, then execute the unchanged declaration separately in CPython/WASI.
A program enters the exercise only when both agree on the entire selected set.
The learning interface receives no name, source, postconditions or documentation.
"""
from __future__ import annotations

from collections import defaultdict, Counter
from itertools import product,islice
from pathlib import Path
import math
import random
import sys
import time
import ast
import numpy as np

from forma.paths import HOME,STATE,HUMAN,read,sha,key,save,seal,require,digest,canonical
from forma.targets import guest,Unit
from forma.concepts import execute,same,kind,value,Term
from forma.python_edge import functions,definition
from forma.project import parse_python
from forma.history import History
from forma.engine import Engineer,Settings
from forma.project import Project
from forma.probe import Interface
from .additional import run_reference
from .revisions import git,objects,OUTPUT,SPLIT
from .migrations import suitable
from .interrogate import control,goal,oracle,POLICIES

FOLDER=STATE/"finite-interface"
DEST=HOME/"results/finite"
LIB=HUMAN/"raw/runtime/lib/python3.12"


def domains(arity):
    words=["","a","b","aA"," a ","14"," aB","0-","x y","abc_9","2025","YY","longer thing"]
    letters=["".join(t)for t in product("aqB ",repeat=3)]
    integers=[i for i in range(-38,39)]
    vectors=[list(row)for row in product((-2,0,1,7),repeat=3)]
    options=[integers,list(dict.fromkeys(words+letters)),vectors]
    for j,kinds in enumerate(product(range(3),repeat=arity)):
        r=random.Random(405+j)
        slots=[r.sample(options[k],min(len(options[k]),80 if arity==1 else 12 if arity==2 else 6))for k in kinds]
        calls=list(product(*slots))
        r.shuffle(calls)
        yield kinds,calls[:72]


def candidates():
    for path in sorted(LIB.rglob("*.py")):
        raw=path.read_bytes()
        if len(raw)<220000 and b"\0"not in raw:
            yield "stdlib",path.relative_to(LIB).as_posix(),raw
    for name in SPLIT["transfer"]:
        records=read(OUTPUT/f"{name}.json")["changes"]
        if not records:continue
        parent=sorted(records,key=lambda r:r["date"])[-1]["parent"]
        files=git(name,"ls-tree","--full-tree","-rz",parent)
        with objects(name)as retrieve:
            for row in files.split(b"\0"):
                if not row:
                    continue
                left,path=row.split(b"\t",1)
                mode,t,oid=left.decode().split()
                path=path.decode("utf8","replace")
                if not mode.startswith("100")or t!="blob"or not suitable(path)or not path.endswith(".py"):
                    continue
                raw=retrieve(oid,220000)
                if raw:
                    yield name,path,raw


def domain(function):
    for kinds,calls in domains(len(function.parameters)):
        ready=[]
        for row in calls:
            answer=execute(function.term,[row])
            if answer is not None:
                ready.append([list(row),answer[0]])
        # This is conditional on valid observations. No correctness claim over exceptional inputs.
        if len(ready)>=30 and len({key(y)for x,y in ready})>=2:
            return kinds,ready,len(calls)
    return None


def collect():
    stages=defaultdict(Counter)
    shown=[]
    probes={}
    later={}
    originals=[]
    selected=set()
    for repo,path,raw in candidates():
        stats=stages[repo]
        stats["files"]+=1
        try:text=raw.decode()
        except UnicodeError:continue
        tree=parse_python(text)
        if tree is None:continue
        stats["all_top_level_functions"]+=sum(isinstance(v,ast.FunctionDef)for v in tree.body)
        for f in functions(text):
            stats["signatures"]+=1
            if not f.term or not f.term.uses or not f.term.args or len(f.parameters)>3:
                continue
            stats["projected"]+=1
            tag=key([len(f.parameters),f.term.identity])
            if tag in selected:
                stats["duplicate"]+=1
                continue
            if not (assignment:=domain(f)):
                stats["domain_missing"]+=1
                continue
            kinds,rows,count=assignment
            try:
                reply,evidence=run_reference(f.declaration,f.name,[r for r,y in rows])
            except (ValueError,SyntaxError,TypeError,OverflowError):
                stats["guest_unavailable"]+=1
                continue
            if not all(g and same(z,y)for (g,z),(_,y) in zip(reply,rows,strict=True)):
                stats["mismatch"]+=1
                continue
            selection=len(shown)
            selected.add(tag)
            identity="interface/"+str(selection)
            # Two observations. Other calls are reserved for limited interrogation and scoring.
            first,offer,rest=rows[:2],rows[2:14],rows[14:]
            require(len({key(r)for r,y in rows})==len(rows),"Duplicate input")
            shown.append(dict(identity=identity,name="behavior",inputs=first,
                    available=[x for x,y in offer],brief="Reproduce the observed behavior.",
                    source=key([identity,evidence["source"]])))
            probes[identity]=dict(values=[y for x,y in offer],record=key([identity,evidence["source"],offer]))
            later[identity]=rest
            originals.append(dict(id=identity,project=repo,path=path,line=f.line,source=digest(raw),
                     name=f.name,relation=f.term.code,inputs=count,available=len(rows),missing=count-len(rows),
                     source_proof=evidence,alias=tag))
            stats["admitted"]+=1
        if sum(v["files"]for v in stages.values())%250==0:
            print(repo,"interfaces",len(shown),flush=True)
    records={k:seal(FOLDER/f"{k}.json",v) for k,v in (("visible",shown),("observed",probes),("reserved",later),
                                                        ("original",originals))}
    seal(FOLDER/"dataset.json",dict(inventory=stages,pins=records,inputs=sha(Path(__file__))))
    print({k:v["admitted"]for k,v in stages.items()},flush=True)


if __name__=="__main__":
    collect()
