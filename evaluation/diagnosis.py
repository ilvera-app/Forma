"""Replay decisions on locked public matrices. The policy sees only the answers it requested."""
from __future__ import annotations

import copy
from collections import defaultdict
import math
import numpy as np
from .freeze import *
from forma.inquiry import Hypotheses,archive,matrix
from forma.train import Comparison
from forma.mind import Mind
from .programs import Removed


def attempt(original,brain,mode,seed,reply):
    rng=np.random.default_rng(seed)
    hypotheses=copy.copy(original)
    hypotheses.asked=[]
    hypotheses.remaining=original.remaining.copy()
    hypotheses.open=original.open.copy()
    observed=[]
    scores=[]
    started=time.perf_counter()
    for _ in range(min(8,len(original.raw))):
        i,p=hypotheses.next(brain,mode,drive=.25,rng=rng)
        require(not any(a==i for a,b in observed),"Repeated test")
        seen=reply(i)
        observed.append([i,seen])
        scores.append(p)
        hypotheses.observe(i,seen)
        if seen:
            break
    return dict(order=observed,first=bool(observed[0][1]),found=bool(observed[-1][1]),
                ms=1000*(time.perf_counter()-started),open=int(hypotheses.open.sum()))


def run():
    frozen()
    common=Mind()
    variants=dict(shared=common,frequency=common,split=common,prior=common,random=common,
                  separate=Comparison("separate"),local=Comparison("local"),no_context=Removed())
    results=[]
    started=time.monotonic()
    for project in TARGETS:
        for i,name in enumerate(archive(project)):
            x=matrix(project,name)
            outcomes=matrix(project,name,True)
            require(len(outcomes)==len(x) and np.isin(outcomes,[0,1]).all(),"Incompatible observations")
            t=time.perf_counter()
            base=Hypotheses(x)
            used=1000*(time.perf_counter()-t)
            available=len(outcomes)
            failures=int(sum(map(int,outcomes)))
            def chance(tests):
                return 1-math.comb(available-failures,tests)/math.comb(available,tests)
            row=dict(project=project,revision=name,tests=len(x),alterations=x.shape[1],events=failures,
                     setup_ms=used,methods={},chance=[chance(1),chance(min(available,8))])
            for mode,model in variants.items():
                answer=attempt(base,model,mode,int(key([name,"inquiry"])[:8],16),lambda j:int(outcomes[j]))
                row["methods"][mode]=answer
            results.append(row)
            if len(results)%30==0:
                print(project,len(results),round(time.monotonic()-started,1),flush=True)
            del base,x
    require(len(results)==263,"Incomplete diagnostic replay")
    tables={}
    for project in [*TARGETS,"all"]:
        part=[v for v in results if v["project"]==project or project=="all"]
        table={}
        for name in variants:
            rows=[v["methods"][name]for v in part]
            table[name]=dict(n=len(rows),first=sum(r["first"]for r in rows),
                             within8=sum(r["found"]for r in rows),
                             calls=sum(len(r["order"])for r in rows),
                             ms=np.percentile([r["ms"]for r in rows],[50,95]).tolist())
        table["random_all_expected"]=np.sum([r["chance"]for r in part],axis=0).tolist()
        tables[project]=table
    print({k:v.get("within8")for k,v in tables["all"].items() if type(v)is dict})
    stamp("diagnosis",dict(summary=tables,rows=results,wall=time.monotonic()-started),
          {k:WHOLE/"diagnosis"/f"observations-{k}.json" for k in TARGETS})


if __name__=="__main__":
    run()
