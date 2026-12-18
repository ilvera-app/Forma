"""Use uninstrumented calls on newly generated inputs after all offers have been fixed."""
from __future__ import annotations

import random
from collections import Counter,defaultdict
import numpy as np
from .recall import ROOT,CACHE,SIZE,WORKERS,BUDGET,known,inventory
from forma import lab
from forma.paths import read,key,digest,require,sha,seal,canonical,HOME,MODELS,STATE


def compare():
    contract=read(ROOT/"commit.json")
    metadata=read(ROOT/"roster.json")
    require(contract["original"]==sha(ROOT/"roster.json")and metadata["concealed"]==sha(CACHE/"truth.json"),
            "Missing evaluation information")
    tasks=known()
    truth=read(CACHE/"truth.json")
    origins=inventory()
    rng=random.Random(38491)
    totals=defaultdict(Counter)
    examples=[]
    for item,label in zip(tasks,truth,strict=True):
        j=label["index"]
        require(j==item["index"],"Unbound reference")
        path=CACHE/"examples"/str(j)/"outputs.json"
        pledge=ROOT/f"offers-{j}.json"
        require(sha(path)==read(pledge)["selection"]and sha(pledge)==contract["offers"][str(j)],"Revised proposal")
        initial=origins[j][1]
        a,b,c=label["map"]
        measured={}
        states=[[0,0],[1,0],[0,1],[1,1],[140,34],[58,93]]
        while len(states)<64:
            trial=[rng.randrange(0,120),rng.randrange(0,120)]
            if trial not in states and trial not in [r[0]for r in item["seen"]]:states.append(trial)
        require(len(states)==len({key(r)for r in states})==64,"Duplicate question")
        old_expected=[(a*u+b*v+c)*label["multiplier"]for u,v in states]
        previous=initial["edit"]
        if previous:
            (eval_first,),_=lab.execute([previous],item["target"],states,mode="exact")
            measured["origin"]=dict(agrees=eval_first.matched(old_expected),receipt=eval_first.summary())
            totals["origin"]["offered"]+=1
            totals["origin"]["correct"]+=int(measured["origin"]["agrees"])
        offers=read(path)
        # A least-squares estimator with the same two public examples and no prior.
        visible=item["seen"]
        m=np.asarray([[u,v,1]for (u,v),y in visible],dtype="d")
        vector=np.asarray([y for x,y in visible])
        w=np.linalg.lstsq(m,vector,rcond=None)[0]
        codes={}
        expected=[a*v+b*u+c for u,v in states]
        simple=np.array([[u,v,1]for u,v in states])@w
        totals["least_squares"]["offered"]+=1
        totals["least_squares"]["correct"]+=int(np.all(np.abs(simple-expected)<1.e-6))
        for mode,trial in offers.items():
            present=trial["actual"]
            require(trial["work"]["evaluated"]<=BUDGET,"Search ran over budget")
            totals[mode]["evaluated"]+=trial["work"]["evaluated"]
            totals[mode]["recall"]+=int(any(r["source"]==initial["result"]["episode"]for r in trial["link"]))
            if mode in ("another_person","another_project","cold","rollback","removed"):
                require(not trial["link"],"Spilled procedural memory")
            if present:
                text=present["program"]
                codes[digest(text.encode())]=text
        results={}
        if codes:
            replies,_=lab.execute(list(codes.values()),item["later"],states,mode="exact")
            results={t.source:t for t in replies}
        for mode,trial in offers.items():
            present=trial["actual"]
            if not present:continue
            u=digest(present["program"].encode())
            reply=results[u]
            need=[v+int(mode=="changed")for v in expected]
            ok=reply.matched(need)
            learned=any(r["source"]==initial["result"]["episode"]and r["plan"]==present["id"]for r in trial["link"])
            totals[mode].update(offered=1,correct=int(ok),exact_recall=int(learned),attributed=int(learned and ok),
                   wrong=sum(not v for v in reply.flags(need)))
            measured[mode]=dict(agrees=ok,recalled=learned,receipt=reply.summary())
        require(offers["rollback"]["actual"]==offers["cold"]["actual"]or
              (offers["rollback"]["actual"]and offers["cold"]["actual"]and
              offers["rollback"]["actual"]["id"]==offers["cold"]["actual"]["id"]),"Rollback diverged")
        require(not (offers["shared"]["actual"]and offers["changed"]["actual"])or
              offers["shared"]["actual"]["id"]!=offers["changed"]["actual"]["id"],"Old result survived contradiction")
        examples.append(dict(index=j,inputs=states,results=measured))
    for k,v in sorted(totals.items()):print(k,dict(v))
    detail=seal(CACHE/"grade.json",examples)
    print(seal(ROOT/"results.json",dict(method=sha(__file__),source=sha(ROOT/"commit.json"),n=len(tasks),
             observations=detail,measurements=totals,extra=64,roles_inverted=True,explicit_names=False,
             words="held off for the controlled composition",interpretation="controlled invented affine tasks")))


if __name__=="__main__":compare()
