"""Test action-role learning and lift every answer back to the full interface before grading."""
from __future__ import annotations

import fnmatch
from collections import Counter
import itertools
from pathlib import Path
import random
from statistics import median
import sys
import time
from .role_inputs import ROOT,DEST,LETTERS,PROTOCOL
from .fresh_patterns import OUT
from .future_inputs import REPORT,CHARS
from . import consequences,futures
from forma import roles,rehearse,dynamics
from forma.paths import read,key,digest,sha,seal,canonical,require,save,atomic
from forma.dynamics import Dynamics,Instrument,Student

GROUPS={"first":REPORT,"unused":OUT,"paths":DEST}


def pins():
    return dict(code=[sha(f.__file__)for f in (roles,rehearse,dynamics,consequences,futures)],script=sha(__file__),
                data={k:sha(p/"manifest.json")for k,p in GROUPS.items()},protocol=sha(PROTOCOL))


def fit(task,letters,names,extra):
    rng=random.Random(task["seed"])
    order="".join(rng.sample(letters,len(letters)))
    def answer(seq):
        return int(fnmatch.fnmatchcase(futures.as_text(seq,order),task["pattern"]))
    given=futures.symbols(task["accepted"],order)
    out={}
    for mode in ("full","compact","smaller","cold","records")if extra else ("compact","smaller"):
        then=time.perf_counter()
        reader=Instrument(len(letters),answer,task["uid"],3000 if mode=="smaller"else 12000)
        if mode=="full":
            learner=Student(reader)
            model=rehearse.practice(learner,[given],seed=task["seed"])
        else:
            learner=roles.Roles(reader)
            if mode=="records":observed=[futures.symbols(t,order)for t in names]
            elif mode=="cold":observed=[]
            else:observed=[given]
            model=learner.learn(observed,seed=task["seed"])
        if model:
            idx=futures.symbols(letters,order)
            model=Dynamics(model.output,tuple(tuple(row[i]for i in idx)for row in model.transitions))
        out[mode]=dict(cost=reader.cost,events=reader.events,positive=sum(reader.responses.values()),
                    ms=1000*(time.perf_counter()-then),model=model.pack()if model else None,
                    profile=learner.summary(),history=key(reader.transcript()))
    return dict(uid=task["uid"],predictions=out)


def predict():
    ref=pins()
    seal(DEST/"inputs.json",ref)
    all_pins={}
    start=time.perf_counter()
    for group,folder in GROUPS.items():
        doc=read(folder/"manifest.json")
        identity={s["project"]:s for s in doc["inventory"]}
        for j,t in enumerate(doc["targets"]):
            f=ROOT/group/(t["uid"]+".json")
            if not f.exists():
                sources=[]
                if group=="paths":
                    path=ROOT/"paths"/(t["project"]+".json")
                    require(sha(path)==identity[t["project"]]["names"],"Changed local evidence")
                    sources=read(path)
                row=fit(t,doc["labels"],sources,group=="paths")
                atomic(f,canonical(dict(row,profile=key(ref))))
            require(read(f)["profile"]==key(ref),"Stale decision")
            all_pins[t["uid"]]=sha(f)
            if (j+1)%20==0:print(group,j+1,round(time.perf_counter()-start,1),flush=True)
    require(pins()==ref,"Code changed during run")
    seal(DEST/"decisions.json",dict(version=ref,files=all_pins))


def trial(item,letters,answers):
    # The specification reads the whole name. Planner and learner have already been frozen.
    saved=futures.CHARS
    try:
        futures.CHARS=letters
        ref=futures.reference(item["pattern"])
    finally:
        futures.CHARS=saved
    rng=random.Random(93811+item["seed"])
    sample=futures.symbols(item["accepted"],letters)
    seen=set(sample[:i]for i in range(len(sample)+1))
    while len(seen)<96:
        w=tuple(rng.choices(range(len(letters)),k=rng.randint(1,12)))
        seen.add(w)
    native=0
    for q,start in ref.access.items():
        for ending in [(),*((a,)for a in range(len(letters)))]:
            seq=start+ending
            require(bool(ref.forecast(seq))==fnmatch.fnmatchcase(futures.as_text(seq,letters),item["pattern"]),
                    "Specification drift")
            native+=1
    checks={}
    for k,row in answers["predictions"].items():
        m=Dynamics.restore(row["model"])if row["model"]else None
        witness=ref.difference(m)if m else None
        q=row["profile"]
        checks[k]=dict(exact=m is not None and witness is None,states=len(m)if m else 0,
            difference=None if witness is None else futures.as_text(witness,letters),
            calls=row["cost"],events=row["events"],ms=row["ms"],positive=row["positive"],
            roles=q.get("roles",len(letters)),remaining=q["remaining_conflicts"],
            goals=futures.coverage(ref,m,sorted(seen)))
    return dict(uid=item["uid"],project=item["project"],native=native,scores=checks)


def judge():
    pin=read(DEST/"decisions.json")
    require(pin["version"]==pins(),"Grading on changed code")
    for group,folder in GROUPS.items():
        doc=read(folder/"manifest.json")
        results=[]
        for item in doc["targets"]:
            f=ROOT/group/(item["uid"]+".json")
            require(sha(f)==pin["files"][item["uid"]],"Different output")
            results.append(trial(item,doc["labels"],read(f)))
        summary={}
        for k in results[0]["scores"]:
            batch=[r["scores"][k]for r in results]
            total=Counter()
            for r in batch:total.update(r["goals"])
            s=dict(n=len(batch),exact=sum(r["exact"]for r in batch),
                   overfit=sum(not r["exact"] and not r["remaining"]for r in batch),
                   positive=sum(r["positive"]>0 for r in batch),goal=dict(total))
            for name in ("roles","calls","events","ms"):
                s[name]=median(r[name]for r in batch)
            print(group,k,s["exact"],"/",s["n"],"overfit",s["overfit"],"roles",s["roles"],
                  "actions",s["calls"],"time",round(s["ms"],2),flush=True)
            summary[k]=s
        save(DEST/(group+".json"),dict(results=results,summary=summary,submitted=sha(DEST/"decisions.json")))


def retention():
    records=[]
    for version in consequences.VERSIONS:
        with consequences.sandbox(version)as (origin,test):
            for budget in (160,420,820,1400):
                batch=[]
                for seed in consequences.SEEDS:
                    student=roles.Roles(Instrument(consequences.WIDTH,test,origin,budget))
                    m=student.learn(seed=seed)
                    held=consequences.rate(dynamics.judge_paths(consequences.WIDTH,256,
                                      excluded=student.reader.responses,seed=seed+200000),test)
                    batch.append(dict(correct=dynamics.evaluate(m,held)["matches"]if m else 0,cost=student.reader.cost,
                            exact=m is not None and consequences.close(version,test,m)["agrees"],
                            plan=m is not None and consequences.choice(m,test)["verified"]))
                record=dict(version=version,cap=budget,exact=sum(s["exact"]for s in batch),
                      plan=sum(s["plan"]for s in batch),correct=sum(s["correct"]for s in batch),seeds=batch)
                records.append(record)
                print(version,budget,record["exact"],record["plan"],flush=True)
    save(DEST/"retention.json",dict(lock=pins(),controls=records))


if __name__=="__main__":
    for job in sys.argv[1:]:
        {"predict":predict,"judge":judge,"retention":retention}[job]()
