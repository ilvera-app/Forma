"""Condition on full or sampled alternatives in the same committed intervention bank."""
from __future__ import annotations

import sys
import time
from collections import Counter
import numpy as np

from . import interventions as experiment
from . import distribution_train
from .distribution_fit import practice,R,WORK,locations
from .induction import FOLDS,SEEDS,inputs
from .public_data import SOURCE,REPORT,POLICY
from .transactions import build
from .distribution_train import MODELS_OF_CHOICE,PARAMS,WEIGHTS
from forma import distribution,learn,change
from forma.mind import Mind
from forma.paths import read,key,digest,require,sha,seal,save,canonical,HOME,MODELS,atomic

EXTRA=("count_cost","size_cost","older_cost","consensus")


def student(m):
    record=read(PARAMS/(m+".json"))
    file=WEIGHTS/(m+".npz")
    require(sha(file)==record["model"]and record["origin"]["script"]==sha(distribution_train.__file__)
            and record["origin"]["features"]==sha(distribution.__file__),"Unknown student")
    return Mind(file) if m=="nonlinear" else distribution.Preference(file)


def policies():
    return {m:student(m)for m in MODELS_OF_CHOICE}


def try_all(lesson,trained):
    scores={}
    for m,model in trained.items():
        scores[m]=(model.read("repair",lesson.raw).logits if m=="nonlinear"else model.read(lesson.raw))
    cost=lesson.cost
    base=scores["full-1"]
    scores.update(count_cost=lesson.support-cost,size_cost=change.scale(base)-.5*cost,
               older_cost=change.scale(lesson.first.logits)-.5*cost,
               consensus=change.scale(base)+.55*change.scale(lesson.first.logits)-.33*cost)
    return scores


def record(part,i):
    before=time.perf_counter()
    root=experiment.directory(part,"crossfit")
    commit=read(root/"commit.json")
    offers=root/f"offers-{i}.json"
    tag=sha(offers)
    require(tag==commit["files"][offers.name]and experiment.pins()==commit["pins"],"Proposals changed")
    if part=="transfer":require(sha(root.parent/"choice.json")==commit["chosen"],"Unbound decision")
    candidates=read(offers)["output"]
    observed,prior,_=experiment.readers()
    trained=policies()
    runs={}
    for row in inputs(part)[i::experiment.PARTS]:
        ident=row["id"]
        offer=candidates[ident]
        if "unsupported"in offer:
            runs[ident]=None
            continue
        begin=time.perf_counter()
        program,base,marks=build(row["source"],observed)
        opts=program.actions
        require(offer["base"]==base and offer["interventions"]==[[a.start,a.end,a.new]for a in opts],
                "Candidate bank changed")
        score=change.estimate(program,opts,marks,prior)
        estimated=time.perf_counter()
        choices=try_all(score,trained)
        ordered=np.asarray(sorted(range(len(opts)),key=lambda t:(opts[t].start,opts[t].end,opts[t].identity)))
        def ordering(v):return ordered[np.argsort(-v[ordered],kind="stable")[:experiment.CAP]].tolist()
        require(ordering(score.first.logits)==offer["order"]["natural"],"Changed initial reading")
        runs[ident]=dict(order={name:ordering(logits)for name,logits in choices.items()},
            ms=round((time.perf_counter()-estimated)*1000,3))
    require(set(runs)==set(candidates),"Partial proposals")
    seal(R/part/f"offers-{i}.json",dict(bank=tag,commit=sha(root/"commit.json"),script=sha(__file__),
           weights={m:t.identity for m,t in trained.items()},offers=runs))
    print(part,i,len(runs),round(time.perf_counter()-before,1),flush=True)


def commit(part):
    root=experiment.directory(part,"crossfit")
    pre=sha(root/"commit.json")
    manifest={}
    models=policies()
    for i in range(experiment.PARTS):
        p=R/part/f"offers-{i}.json"
        data=read(p)
        require(data["script"]==sha(__file__)and data["commit"]==pre and data["weights"]==
                {m:t.identity for m,t in models.items()}and data["bank"]==sha(root/p.name),"Changed policy")
        manifest[p.name]=sha(p)
    print("sealed alternatives",seal(R/part/"commit.json",dict(files=manifest,method=sha(__file__),original=pre)))


def report(part):
    root=experiment.directory(part,"crossfit")
    old=read(root/"commit.json")
    extra=read(R/part/"commit.json")
    require(extra["method"]==sha(__file__) and sha(root/"commit.json")==extra["original"],"Changed records")
    names=(*experiment.NAMES,*MODELS_OF_CHOICE,*EXTRA)
    rows=read(SOURCE/(part+".json"))
    ordered={}
    by_id={s["id"]:s for s in rows}
    clocks=[]
    for i in range(experiment.PARTS):
        name=f"offers-{i}.json"
        score=read(root/f"audited-{i}.json")
        require(sha(R/part/name)==extra["files"][name]and sha(root/name)==old["files"][name]and
                score["stamp"]==extra["original"],"Stale evaluation")
        revised=read(R/part/name)["offers"]
        for code,offer in read(root/name)["output"].items():
            labels=score["decisions"][code]
            if "problem"in labels:continue
            correct=set(labels["found"])
            clocks.append(revised[code]["ms"])
            decisions={**offer["order"],**revised[code]["order"]}
            require(set(decisions)==set(names),"Missing comparison")
            ordered[code]={m:next((j+1 for j,t in enumerate(decisions[m]) if t in correct),9999)for m in names}
    group=sorted(set(r["cluster"]for r in rows))
    clusters=np.asarray([group.index(v["cluster"])for v in rows])
    rng=np.random.default_rng(59123)
    samples=rng.integers(len(group),size=(4000,len(group)))
    counts=np.bincount(clusters)[samples].sum(1)
    def interval(x):
        ratios=np.bincount(clusters,x,minlength=len(group))[samples].sum(1)/counts
        return np.percentile(100*ratios,[2.5,97.5]).round(3).tolist()
    results={}
    q={}
    for method in names:
        rank=np.array([ordered.get(item["id"],{}).get(method,9999)for item in rows])
        q[method]=np.vstack([rank<=1,rank<=8,rank<=64]).astype(float)
    earlier=read(root/"results.json")
    for mode,scores in q.items():
        hits=[int(v.sum())for v in scores]
        if mode in earlier["count"]:require(hits==earlier["count"][mode],"Misaligned scorers")
        results[mode]=dict(hits=hits,gate=[interval(v)for v in scores],
             paired={m:[interval(v-w)for v,w in zip(scores,q[m])]for m in
                 ("previous","shortest","old_cost","old_extended","natural","thin-1","full-1","mean")})
        if mode not in experiment.NAMES:print(mode,*hits)
    seal(R/part/"outcomes.json",dict(tabulation=results,denominator=len(rows),code=sha(__file__),
             comparison=sha(R/part/"commit.json"),budget=experiment.CAP,
             inferred_ms=np.percentile(clocks,[50,95]).tolist(),check=sha(root/"results.json")))


if __name__=="__main__":
    if sys.argv[1]=="predict":record(sys.argv[2],int(sys.argv[3]))
    if sys.argv[1]=="commit":commit(sys.argv[2])
    if sys.argv[1]=="report":report(sys.argv[2])
