"""Candidate portfolios and self-assessment before any extra observations."""
from __future__ import annotations

import sys,itertools,time
from collections import Counter
import numpy as np

from forma import doubt,recombine
from forma.quality import default_models,inventory,readout
from forma.joint import Joint
from forma.imagine import Situation
from forma.concepts import Term,execute,same
from forma.python_edge import definition
from forma.paths import read,key,digest,require,sha,seal,HOME,MODELS,canonical
from .instruments import HOMEQ,OUT,PROTOCOL
from .separate_instruments import load,roster

LIMIT=420
PLACE=HOMEQ/"portfolios"


def engine():
    files={p:sha(HOME/"forma"/(p+".py"))for p in ("construct","quality","meaning","interface","concepts",
             "imagine","joint","evidence","reason","recombine","probe","doubt","targets","python_edge","mind")}
    models={p:sha(MODELS/p)for p in ("whole.npz","generalize.npz","effect-words.npz","effects.npz","effects.json")}
    return dict(models=models,files=files,study=sha(PROTOCOL),source=sha(__file__),budget=LIMIT)


def specification(part):
    return dict(policy=engine(),meter=sha(OUT/f"owners-{part}.json"),data=part)


def freeze(part):
    print(part,len(roster(part)),seal(OUT/f"portfolios-{part}.json",specification(part)))


def pinned(part):
    f=OUT/f"portfolios-{part}.json"
    require(key(read(f))==key(specification(part)),"Another model")
    return sha(f)


def search(brain,seen):
    sit=Situation(seen)
    grounding,model=default_models()
    prior=grounding.read("",None)
    samples={}
    ledger=[]
    seen=set()
    for m,cost in (("earlier",160),("types",128),("effects",132)):
        if m=="earlier":
            basket=inventory(brain,sit,prior,budget=cost)
            seen.update(sit.records)
        else:basket=recombine.solve(sit,budget=cost,mode=m,solutions=14,used=seen)
        if basket.evaluated>cost:raise RuntimeError("Limit")
        ledger.append(dict(policy=m,tries=basket.evaluated,matches=len(basket.matches)))
        for x in basket.matches:
            if x.t.size>72:continue
            u=Term.read(x.t.code)
            values=execute(u,sit.rows)
            if not values or not all(same(v,w)for v,w in zip(values,sit.target,strict=True)):
                raise RuntimeError("Illusory match")
            samples.setdefault(x.t.identity,x)
            seen.add(u.identity)
    require(sum(s["tries"]for s in ledger)<=LIMIT,"Budget overrun")
    if not samples:return [],ledger
    items=list(samples.values())
    original,quality,_=readout(brain,sit,items,prior,brain.branch("survive"))
    ranked=sorted(range(len(items)),key=lambda i:(-original[i],items[i].t.size,items[i].t.identity))[:24]
    offers=[dict(term=items[i].t.code,confidence=float(quality.p[i]),score=float(original[i]),
                 route=items[i].route)for i in ranked]
    return offers,ledger


def try_case(brain,public):
    before=time.monotonic()
    evidence=public["examples"]
    answers,charge=search(brain,evidence)
    base=dict(options=answers,assessment=None,cost=charge)
    if answers:
        terms=[Term.read(v["term"])for v in answers]
        confidence=[q["confidence"]for q in answers]
        sit=Situation(evidence)
        facts,x,forecast=doubt.represent(sit,terms,confidence,public["queries"])
        base["assessment"]=dict(features=facts.astype("f").tolist(),calls=x.astype("f").tolist(),predictions=forecast)
        names=tuple(f"x{i}"for i in range(sit.input_n))
        for t in terms:definition("respond",names,t)
    base["ms"]=round(1000*(time.monotonic()-before),3)
    return base


def run(part,worker):
    pin=pinned(part)
    brain=Joint()
    files={}
    start=time.monotonic()
    cases=0
    for j,row in enumerate(roster(part)[worker::4]):
        public=load(part,row,"inputs")
        name=row["owner"]
        dest=PLACE/part/(name+".json")
        if not dest.exists():
            try:result=try_case(brain,public)
            except (ValueError,TypeError,OverflowError,IndexError,RecursionError)as exc:
                result=dict(options=[],assessment=None,cost=[],ms=0,error=type(exc).__name__+": "+str(exc)[:100])
            seal(dest,dict(pin=pin,visible=key(public),result=result))
        receipt=read(dest)
        require(receipt["visible"]==row["question"]and receipt["pin"]==pin,"Earlier source mismatch")
        if receipt["result"]["options"]:cases+=1
        files[name]=sha(dest)
        if j%20==0:print(part,worker,j+1,round(time.monotonic()-start,2),flush=True)
    require(pinned(part)==pin,"Runtime changed")
    print(part,worker,len(files),cases,seal(OUT/f"observed-{part}-{worker}.json",dict(pin=pin,files=files)),flush=True)


def collect(part):
    lock=pinned(part)
    files={}
    for i in range(4):
        r=read(OUT/f"observed-{part}-{i}.json")
        require(r["pin"]==lock,"Crossed evidence")
        files.update(r["files"])
    portfolio=[]
    for row in roster(part):
        value=row["owner"]
        f=PLACE/part/(value+".json")
        require(sha(f)==files[value],"Changed candidate")
        p=read(f)
        require(p["pin"]==lock and p["visible"]==row["question"],"Mixed questions")
        portfolio.append((row,p["result"]))
    return portfolio,dict(pin=lock,files=key(files))


if __name__=="__main__":
    for part in sys.argv[3:]:
        if sys.argv[1]=="run":run(part,int(sys.argv[2]))
        elif sys.argv[1]=="freeze":freeze(part)
        elif sys.argv[1]=="check":
            items,pins=collect(part)
            print(pins,Counter(s.get("error")for r,s in items))
