"""Independent test of frozen historical repair proposals against each successor."""
from __future__ import annotations

import ast
from collections import Counter
import sys
import time

from .history_predict import HERE,DEST,LIMITS,reveal
from .historical import REPOS
from .project_grade import remeasure
from forma import lab,sweep
from forma.contracts import Collection,project_function
from forma.paths import read,key,digest,require,sha,seal,save,canonical


def lock(root=DEST):
    runs={}
    for name in REPOS:
        p=root/name
        f=read(p/"prediction.json")
        selection=read(p/"selection.json")
        require(sha(p/"prediction-policy.json")==f["policy"],"Changed model")
        require(sha(HERE/name/"challenges.json")==selection["input"] and
                sha(HERE/name/"private/grading.json")==selection["score"],"Incomplete case")
        for r,v in zip(f["records"],read(HERE/name/"challenges.json"),strict=True):
            require(r["input"]==key(v),"Changed task")
        runs[name]=dict(declared=sha(p/"prediction.json"),selection=sha(p/"selection.json"))
    return seal(root/"frozen.json",dict(runs=runs,score=sha(__file__)))


def structure(text,target):
    q=ast.parse(text)
    v=next(x for x in q.body if isinstance(x,ast.FunctionDef)and x.name==target)
    if ast.get_docstring(v,clean=False) is not None:v.body=v.body[1:]
    return key(ast.dump(v))


def outcomes(name,r,truth,output=HERE):
    batch=output/name/"submitted"/r["id"]
    symbol=truth["target"]
    location=truth["path"]
    results={}
    extra={}
    if r["group"]!="earlier":
        if r.get("evidence"):require(sha(batch/"search.json")==r["evidence"],"Unbound decision")
        results={k:v["program"]for k,v in r["options"].items()}
    else:
        p=reveal(HERE/name/"input"/r["id"])
        view=batch/"final"
        require(p.revision==r["current"] and sha(view/"search.json")==r["search"]and
                sha(view/"summary.json")==r["report"],"Unbound project")
        old=Collection(p)
        tasks=read(view/"search.json")
        desired=key([location,symbol])
        summary=read(view/"summary.json")
        extra=dict(detected=desired in {v["subject"]for v in summary["detected"]},
            provided_targets=0,files=len(p.files),attempts=summary["reviewed"],findings=len(summary["detected"]),
            choice=summary["decision"]["status"],time=read(view/"timing.json"))
        for k in LIMITS.methods:
            version,details,missed=sweep.consider(p,old,tasks,k,())
            if k=="full":
                if not summary["decision"]["chosen"]:continue
                require(version.revision==summary["decision"]["chosen"]["revision"],"Wrong public decision")
            if desired in {d["subject"]for d in details}:
                results[k]=project_function(version.source(location),location,symbol).source
    return results,extra


def score(root=DEST,output=HERE):
    start=time.monotonic()
    evidence=lock(root)
    all_cases=[]
    for name in REPOS:
        tests=read(HERE/name/"private/grading.json")
        records=read(root/name/"prediction.json")["records"]
        for r,t in zip(records,tests,strict=True):
            require(r["id"]==t["id"]and r["group"]==t["group"],"Different challenge")
            options,extra=outcomes(name,r,t,output)
            symbol=t["target"]
            old=t["original"]
            correct=t["successor"]
            seen=set(key(x)for x,y in t["visible"])
            probes=t["queries"]
            require(not set(map(key,probes))&seen,"Reused a public observation")
            sources=list(dict.fromkeys([correct,old,*options.values()]))
            observed,results,cost=remeasure(sources,symbol,probes)
            state={}
            for k,raw in dict(options,unmodified=old).items():
                actual=results.get(raw)
                state[k]=dict(program=digest(raw.encode()),extra=actual,
                   matched=bool(actual and actual["agrees"] and len(observed)>=3),
                   exact=structure(raw,symbol)==structure(correct,symbol))
            oldline=next(x for x in t["control"][0]["observed"]if x["ran"])
            metadata=t["change"]
            case=dict(id=r["id"],program=symbol,path=t["path"],project=name,group=t["group"],cost=cost,
              commit=metadata["commit"],parent=metadata["parent"],date=metadata["date"],context=extra,
              provenance=t["seal"],cases=len(t["visible"]),results=state,error=r["error"],time=r["seconds"],
              observed=key(observed),positive=key(t["control"][1]))
            all_cases.append(case)
    out={}
    for group in ("earlier","later","generated"):
        selected=[c for c in all_cases if c["group"]==group]
        stats=dict(tasks=len(selected),covered=sum(c["cost"]["count"]>=3 for c in selected),
             probes=sum(c["cost"]["count"]for c in selected),errors=sum(c["error"]is not None for c in selected))
        for mode in (*LIMITS.methods,"unmodified"):
            replies=[j["results"][mode] for j in selected if mode in j["results"]]
            stats[mode]=dict(suggested=len(replies),exact=sum(v["exact"]for v in replies),
                        additional=sum(v["matched"]for v in replies))
        out[group]=stats
        print(group,stats,flush=True)
    save(root/"results.json",dict(evidence=evidence,groups=out,references=all_cases,seconds=time.monotonic()-start))


if __name__=="__main__":
    if sys.argv[1]=="commit":print(lock())
    elif sys.argv[1]=="score":score()
