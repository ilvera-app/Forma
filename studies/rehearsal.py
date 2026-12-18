"""One prior pattern group, one new group, and a cross-task retention check."""
from __future__ import annotations

from collections import Counter
import fnmatch
import random
import time
import sys
from pathlib import Path
from statistics import median

from .fresh_patterns import PROTOCOL,DIR,OUT
from . import futures,consequences
from .future_inputs import REPORT,CHARS,BUDGET
from forma.dynamics import Dynamics,Instrument,Student,judge_paths,evaluate
from forma import dynamics,rehearse
from forma.paths import read,key,digest,sha,seal,canonical,require,save,atomic

TASKS=("earlier","unseen")
CONTROLS=("first","with_example","observed","plus_memory","without","smaller")


def names():
    m=read(OUT/"manifest.json")
    original=read(REPORT/"manifest.json")
    require(m["parent"]==sha(REPORT/"manifest.json")and m["contract"]==sha(PROTOCOL)
            and original["learner"]==sha(dynamics.__file__),"Study mismatch")
    old={x["pattern"]for x in original["targets"]}
    require(not old&{x["pattern"]for x in m["targets"]},"Test overlap")
    items={}
    for s in m["inventory"]:
        p=DIR/"observations"/(s["project"]+".json")
        require(sha(p)==s["names"],"Changed name experience")
        items[s["project"]]=read(p)
    return dict(earlier=original["targets"],unseen=m["targets"]),items


def pins():
    return dict(mechanism=sha(rehearse.__file__),adapter=sha(__file__),world=sha(dynamics.__file__),
                reference=sha(futures.__file__),retention=sha(consequences.__file__),group=sha(OUT/"manifest.json"))


def fit(t,earlier,inventory,*,first):
    seed=t["seed"]
    rng=random.Random(seed)
    alphabet="".join(rng.sample(CHARS,len(CHARS)))
    given=futures.symbols(t["accepted"],alphabet)
    seen=inventory[t["project"]]
    prior=[v["accepted"]for v in earlier]
    if first:prior=[] # no privileged examples recycled into the earlier study
    def stream(sample):
        return (futures.symbols(v,alphabet)for v in sample)
    def answer(seq):
        return int(fnmatch.fnmatchcase(futures.as_text(seq,alphabet),t["pattern"]))
    output={}
    for method in CONTROLS:
        if first and method in ("observed","plus_memory","without"):continue
        then=time.perf_counter()
        source=Instrument(len(alphabet),answer,t["uid"],3000 if method=="smaller"else BUDGET)
        student=Student(source)
        if method=="first":model=student.learn("adaptive",seed,examples=[given])
        else:
            samples=[given]
            if method=="observed":
                samples=stream(seen)
            if method=="plus_memory":
                samples=stream(list(dict.fromkeys([*prior,*seen]))[:1536])
            if method=="without":samples=[]
            model=rehearse.practice(student,samples,seed=seed)
        m=futures.normalize(model,alphabet)
        output[method]=dict(model=m.pack()if m else None,states=len(m)if m else 0,
                     cost=source.cost,events=source.events,ms=1000*(time.perf_counter()-then),
                     evidence=key(source.transcript()),summary=student.summary(),
                     acquired_positive=sum(source.responses.values()))
    return dict(uid=t["uid"],decisions=output)


def forecast():
    tasks,inventory=names()
    lock=pins()
    seal(OUT/"policy.json",lock)
    out={}
    start=time.perf_counter()
    for part in TASKS:
        out[part]={}
        for j,t in enumerate(tasks[part]):
            path=DIR/part/(t["uid"]+".json")
            if not path.exists():
                row=fit(t,tasks["earlier"],inventory,first=part=="earlier")
                atomic(path,canonical(dict(row,profile=lock)))
            require(read(path)["profile"]==lock,"Old forecast")
            out[part][t["uid"]]=sha(path)
            if j%10==0:print(part,j+1,round(time.perf_counter()-start,1),flush=True)
    require(pins()==lock,"Mechanism changed")
    seal(OUT/"predicted.json",dict(files=out,profile=lock))


def compare(before,after):
    a=before["source"]
    b=after["source"]
    witness=a.difference(b)
    scores={}
    for k,x in before.items():
        y=after[k]
        if x and y:
            t=x.difference(y)
            scores[k]=bool(t is None and witness is None or t is not None and witness is not None
                     and len(t)==len(witness)and a.forecast(t)!=b.forecast(t))
        else:scores[k]=False
    return scores


def score():
    tasks,_=names()
    lock=read(OUT/"predicted.json")
    require(pins()==lock["profile"],"Changed grade")
    for group in TASKS:
        previous=None
        diffs=[]
        outcomes=[]
        for item in tasks[group]:
            uid=item["uid"]
            path=DIR/group/(uid+".json")
            require(lock["files"][group][uid]==sha(path),"Altered answer")
            record=read(path)
            result,models=futures.assessment(item,record)
            for k,entry in record["decisions"].items():
                result["scores"][k]["acquired"]=entry["acquired_positive"]
            if previous:diffs.append(compare(previous,models))
            previous=models
            outcomes.append(result)
        summary={}
        for name in previous:
            rows=[r["scores"][name]for r in outcomes]
            total=Counter()
            for s in rows:total.update(s["goals"])
            results=dict(exact=sum(v["correct"]for v in rows),
               overfit=sum(v["conflicts"]==0 and not v["correct"]for v in rows),
               positive=sum(v.get("acquired",0)>0 for v in rows),goals=dict(total),
               different=sum(v[name]for v in diffs),abstained=sum(v["states"]==0 for v in rows))
            for k in ("ms","calls","events","states"):
                v=[s[k]for s in rows if s[k]is not None]
                if v:results[k]=dict(median=median(v),total=sum(v))
            summary[name]=results
            print(group,name,results["exact"],results["positive"],total["invalid"],results["different"],flush=True)
        save(OUT/(group+".json"),dict(summary=summary,outcomes=outcomes,differences=diffs,profile=pins(),
             tasks=len(outcomes),native=sum(r["native"]for r in outcomes),
             scope="wildcards within known archives, under supplied finite semantics"))


def retention():
    summaries=[]
    expected=read(OUT/"policy.json")
    require(pins()==expected,"Study changed")
    for version in consequences.VERSIONS:
        with consequences.sandbox(version)as (origin,test):
            for budget in (160,420,820,1400):
                batch=[]
                for seed in consequences.SEEDS:
                    student=Student(Instrument(consequences.WIDTH,test,origin,budget))
                    m=rehearse.practice(student,seed=seed)
                    held=consequences.rate(judge_paths(consequences.WIDTH,256,
                                      excluded=student.reader.responses,seed=seed+200000),test)
                    batch.append(dict(correct=evaluate(m,held)["matches"]if m else 0,cost=student.reader.cost,
                            exact=m is not None and consequences.close(version,test,m)["agrees"],
                            plan=m is not None and consequences.choice(m,test)["verified"]))
                record=dict(version=version,cap=budget,exact=sum(s["exact"]for s in batch),
                      plan=sum(s["plan"]for s in batch),correct=sum(s["correct"]for s in batch),seeds=batch)
                summaries.append(record)
                print(version,budget,record["exact"],record["plan"],flush=True)
    save(OUT/"retention.json",dict(lock=expected,controls=summaries))


if __name__=="__main__":
    for job in sys.argv[1:]:
        {"forecast":forecast,"score":score,"retention":retention}[job]()
