"""Learn from effects of local interventions. Keep earlier data, calls and judges separate."""
from __future__ import annotations

from collections import defaultdict, Counter
import math
import random
from pathlib import Path
import time,sys
import numpy as np
from .restoration import episodes,competing,BASE,REPORT,pins
from forma import failure,learn,amend
from forma.paths import MODELS,read,key,digest,require,sha,seal,atomic,canonical,save
from forma.learn import fit,save_lessons,load_lessons
from forma.mind import Mind,Lesson,pack

SEEDS=(404,808,2408)


def prepare(part):
    records=[]
    metadata=[]
    summary=Counter()
    begin=time.monotonic()
    drifts=[]
    for i,(workload,r,measure)in enumerate(episodes(part)):
        summary["problems"]+=1
        if not measure["rows"]:continue
        trace,bank,keys=competing(workload,r)
        observed=measure["offers"]
        require([v["id"]for v in measure["rows"]]==observed and len(set(observed))==len(observed),
                "Unlinked test record")
        if keys!=observed:
            order=set(observed)-set(keys)
            drifts.append(dict(workload=measure["workload"],count=len(order),original=observed,replay=keys,
                               fresh_scores={k:bank[k].number("full")for k in set(keys)|set(observed)if k in bank}))
            if not set(observed)<=bank.keys():
                from forma import lab,repair
                levels=lab.coverage(trace,[y for a,y in workload["rows"][:-1]])
                bank,_,_=repair.propose(r["source"],workload["function"],levels,repair.teacher(),maximum=2500)
        # A floating-point rank can move. Only a source digest and the measured call set can own a label.
        calls=key([a for a,y in workload["rows"]])
        for sample in measure["rows"]:
            candidate=bank[sample["id"]]
            binary=digest(candidate.source.encode())
            for entry in [sample["response"],sample.get("confirmation")]:
                require(not entry or (entry["source"]==binary and entry["input"]==calls and
                     entry["target"]==workload["function"]),"Changed measured program or inputs")
            require(sample["y"]is not True or (sample["confirmation"]and
                      sample["confirmation"]["producer"]["mode"]=="exact"),"Missing direct observation")
            summary["bound"]+=1
        expected=[v for x,v in workload["rows"][:-1]]
        choices=[v for v in measure["rows"]if v["y"]is not None]
        if len(choices)<2:continue
        ids=[t["id"]for t in choices]
        options=[bank[k]for k in ids]
        mat=amend.Program(r["source"],workload["function"])
        x=failure.describe(mat,trace,expected,options)
        y=[int(t["y"])for t in choices]
        summary["solvable"]+=int(bool(sum(y)))
        summary["positive"]+=sum(y)
        summary["executed"]+=len(y)
        summary["exact_original"]+=sum(t["recovered_original"]and t["y"]for t in choices)
        uid="problem/"+key(workload["subject"])
        lesson=Lesson("repair",uid,x,y,"observed",1. if any(y)else .48)
        ordering={"simple":[-t.action.cost for t in options],"trace":[t.number("structural_trace")for t in options],
                  "prior":[t.number("learned")for t in options],"denoise":[t.number("learned_trace")for t in options]}
        metadata.append(dict(id=measure["workload"],item=uid,observations=key([trace.calls,expected]),
                      proposal=ids,scores=ordering,label=y))
        records.append(lesson)
        if i%100==99:print(part,i+1,round(time.monotonic()-begin,1),flush=True)
    file=BASE/f"{part}.npz"
    save_lessons(file,records)
    receipt=dict(generator=pins(),readout=sha(failure.__file__),script=sha(__file__),examples=sha(file))
    summary["drift"]=len(drifts)
    save(REPORT/f"curriculum-{part}.json",dict(version=receipt,summary=dict(summary),problems=metadata,changes=drifts))
    print("prepared",part,dict(summary),flush=True)


def corpus(part):
    file=BASE/f"{part}.npz"
    rec=read(REPORT/f"curriculum-{part}.json")
    version=rec["version"]
    require(version["examples"]==sha(file)and version["readout"]==sha(failure.__file__)and
            version["script"]==sha(__file__)and version["generator"]==pins(),"Changed history")
    return load_lessons(file),rec


def seed(number):
    cases,records=corpus("fit")
    m,stats=fit(cases,seed=number,steps=560,batch=28,rate=.0015)
    file=BASE/"conditioned"/f"proposal-{number}.npz"
    pack(file,**m.w)
    info=dict(version=records["version"],weights=sha(file),model=stats,code=sha(learn.__file__))
    save(file.with_suffix(".json"),info)
    if number==SEEDS[0]:
        atomic(MODELS/"consequences.npz",file.read_bytes())
        save(MODELS/"consequences.json",info)
    print("fitted",number,round(stats["first_loss"],3),round(stats["last_loss"],3),flush=True)


def assess():
    seen,history=corpus("fit")
    test,validation=corpus("development")
    require(not {r.group for r in seen}&{r.group for r in test},"Crossed histories")
    models={str(i):Mind(BASE/"conditioned"/f"proposal-{i}.npz")for i in SEEDS}
    records=[]
    hits=defaultdict(list)
    for problem,info in zip(test,validation["problems"],strict=True):
        rankings=dict(info["scores"])
        rankings["chance"]=np.random.default_rng(int(info["id"][:8],16)).random(problem.size)
        for label,model in models.items():
            ratings=model.read("repair",problem.x)
            rankings[label]=ratings.logits
        rankings["ensemble"]=np.mean([rankings[str(seed)]for seed in SEEDS],axis=0)
        first=rankings[str(SEEDS[0])]
        rankings["combined"]=first+.65*np.asarray(rankings["denoise"])
        answers={}
        for k,rating in rankings.items():
            ordered=np.argsort(-np.asarray(rating),kind="stable")
            position=next((j+1 for j,t in enumerate(ordered)if problem.y[t]),None)
            hits[k].append(position or 100000)
            answers[k]=position
        records.append(dict(decision=info["id"],program=problem.group,rank=answers))
    summary={k:{str(i):sum(t<=i for t in v)for i in (1,3,5,10,20,30)}for k,v in hits.items()}
    for k,data in summary.items():print(k,*data.values(),flush=True)
    groups=defaultdict(list)
    for row in records:groups[row["program"]].append(row["rank"])
    comparisons={}
    rng=np.random.default_rng(202612)
    for other in ("denoise","trace","simple","chance"):
        matrix=np.array([[sum((v[name]==1)-(v[other]==1)for v in group),len(group)]for group in groups.values()
                        for name in [str(SEEDS[0])]])
        idx=rng.integers(len(matrix),size=(4000,len(matrix)))
        means=matrix[idx].sum(1)
        comparisons[other]=np.quantile(means[:,0]/means[:,1],[.025,.975]).tolist()
    save(REPORT/"development.json",dict(train=history["summary"],development=validation["summary"],
          comparisons=comparisons,subjects=len(groups),scores=summary,details=records,profile=sha(__file__)))


if __name__=="__main__":
    for job in sys.argv[1:]:
        if job in ("fit","development"):prepare(job)
        elif job=="learn":
            for i in SEEDS:seed(i)
        elif job=="grade":assess()
        else:raise ValueError("Unknown job")
