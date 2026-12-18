"""Record independent calls without disclosing unseen implementations to any proposer."""
from __future__ import annotations

import ast
from collections import Counter
import gzip
import json
from pathlib import Path
import time
import sys
import urllib.request

from forma.concepts import value
from forma.intent import public_examples
from forma.paths import STATE,HOME,read,sha,key,save,seal,require,digest,atomic,canonical
from forma.targets import guest,INTERPRETER_SHA
from .additional import run_reference

PATH=STATE/"evaluation/reserved/HumanEvalPlus.jsonl.gz"
URL="https://github.com/evalplus/humanevalplus_release/releases/download/v0.1.10/HumanEvalPlus.jsonl.gz"
EXPECTED="272720b90ac375502c8ed23cd791c2a93dfb22a911641a494da74a426c09f101"
POOL=STATE/"inquiry"
PROTOCOL=HOME/"studies/INTERROGATE.md"


def read_source():
    if not PATH.exists():
        req=urllib.request.Request(URL,headers={"User-Agent":"Forma-evaluation"})
        with urllib.request.urlopen(req,timeout=30)as f:
            data=f.read(925933)
        require(len(data)==925932 and digest(data)==EXPECTED,"Different test release")
        atomic(PATH,data)
    require(sha(PATH)==EXPECTED,"Unexpected reference")
    tasks=list(map(json.loads,gzip.decompress(PATH.read_bytes()).splitlines()))
    require(len(tasks)==164,"Missing tasks")
    return tasks


def record(task):
    name=task["entry_point"]
    identity=task["task_id"]
    code=task["prompt"]+task["canonical_solution"]
    tree=ast.parse(code)
    root=next(v for v in tree.body if isinstance(v,ast.FunctionDef)and v.name==name)
    width=len(root.args.args)
    require(0<width<=12 and not root.args.vararg and not root.args.kwarg,"Unsupported signature")
    allowed={}
    bases=set()
    counts=Counter()
    for part,maximum in [("base_input",12),("plus_input",64)]:
        raw=task[part]
        if part=="plus_input":
            raw=sorted(raw,key=lambda v:key([identity,v]))
        size=0
        counts[part]=len(raw)
        for args in raw:
            if size>=maximum:
                break
            try:
                require(type(args)is list and len(args)==width and len(canonical(args))<4096,"Arity")
                checked=[value(x)for x in args]
            except (TypeError,ValueError,RecursionError,OverflowError):
                counts["incompatible"]+=1
                continue
            tag=key(checked)
            if tag in allowed:
                counts["duplicates"]+=1
                continue
            allowed[tag]=checked
            if part=="base_input":
                bases.add(tag)
            size+=1
    require(len(bases)>=2,"Insufficient base calls")
    require(len(allowed)>=6,"Insufficient other calls")
    outputs,evidence=run_reference(code,name,list(allowed.values()))
    kept=[]
    reserve=[]
    for (tag,args),(status,y) in zip(allowed.items(),outputs,strict=True):
        try:
            require(status==1,"Absent output")
            v=value(y)
        except (ValueError,TypeError):
            counts["absent"]+=1
            continue
        if tag in bases and len(kept)<2:
            kept.append([args,v])
        else:
            reserve.append([args,v])
    require(len(kept)==2 and len(reserve)>=4,"Insufficient scalar or flat results")
    reserve.sort(key=lambda t:key(["independent",identity,t[0]]))
    n=min(24,len(reserve)//2)
    questions=reserve[:n]
    later=reserve[n:]
    require(len({key(a)for a,y in [*kept,*questions,*later]})==len(kept)+len(reserve),"Input leak")
    brief=ast.get_docstring(root)or ""
    # Doctest calls are removed to prevent hidden examples entering through the text reader.
    brief="\n".join(s for s in brief.splitlines()if not list(public_examples(s)) and
                     not s.strip().startswith(">>>") and name+"("not in s and not s.strip().startswith("assert "))
    phrase=brief.strip() or "Reimplement the measured behavior."
    public=dict(identity=identity,name=name,inputs=kept,available=[r for r,y in questions],brief=phrase,
                  source=key([identity,evidence["source"],INTERPRETER_SHA]))
    oracle=dict(values=[y for _,y in questions],record=key([evidence["source"],questions]))
    return public,oracle,later,dict(counts=counts,evidence=evidence)
          

def prepare():
    public=[]
    probes={}
    reserved={}
    counts={}
    errors=[]
    start=time.monotonic()
    for task in read_source():
        ident=task["task_id"]
        try:
            shown,oracle,rest,meta=record(task)
        except (ValueError,TypeError,SyntaxError,RecursionError,OverflowError,StopIteration)as err:
            errors.append(dict(id=ident,reason=str(err)[:120]or type(err).__name__))
            continue
        public.append(shown)
        probes[ident]=oracle
        reserved[ident]=rest
        counts[ident]=meta
        if len(public)%20==0:print("recorded",len(public),round(time.monotonic()-start,1),flush=True)
    require(len(public)+len(errors)==164,"Lost tasks")
    pins=dict(public=seal(POOL/"public.json",public),observations=seal(POOL/"observed.json",probes),
              later=seal(POOL/"reserved"/"later.json",reserved))
    sizes=dict(total=164,eligible=len(public),pool=sum(len(t["available"])for t in public),
              later=sum(len(v)for v in reserved.values()),rejected=len(errors))
    seal(POOL/"manifest.json",dict(files=pins,url=URL,inputs=EXPECTED,protocol=sha(PROTOCOL),
              interface=INTERPRETER_SHA,script=sha(__file__),sizes=sizes,failures=errors,observations=counts))
    print(sizes,Counter(e["reason"]for e in errors),flush=True)


if __name__=="__main__":
    prepare()
