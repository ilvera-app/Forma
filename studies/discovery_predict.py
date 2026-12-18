"""Prediction subprocess only sees anonymous visible calls and unlabelled optional queries."""
import time,os
from concurrent.futures import ProcessPoolExecutor
from .discovery_sources import *
from forma import focus,discover as d,assemble as a
from .focus_sources import LOCAL as PAST,OUT as PROOF

def library():
    pin=read(OUT/"library.json")
    require(pin["engine"]==sha(d.__file__)and pin["weights"]==sha(LOCAL/"library.json"),"Changed engine")
    return read(LOCAL/"library.json")
def init():
    global bank,old
    bank=library();old=focus.load(PAST,PROOF)

def one(payload):
    rows,calls=payload
    results={};work={}
    t=time.perf_counter()
    prev=focus.infer(rows,old)
    results["old"]=prev["programs"][prev["order"][0]]if prev["order"]else None
    work["old"]=dict(attempts=prev["used"],seconds=time.perf_counter()-t)
    for budget in (120,420,1200):
        for lib,tag in [((),"base"),(bank,"learn")]:
            name=tag+str(budget)
            t=time.perf_counter()
            q=a.decide(rows,lib,calls,budget)
            work[name]={k:q[k]for k in ("attempts","retrieved","expanded","states","tests","capped")}
            work[name]["seconds"]=time.perf_counter()-t
            results[name]=q["ranked"][0]["source"]if q["ranked"]else None
            if name=="learn1200":
                original=q
                results["single"]=q["single"]
    return dict(programs=results,work=work,initial=original)

def main():
    data=read(OUT/"split.json")
    for tag in ("visible","queries"):require(sha(LOCAL/(tag+".json"))==data[tag],"Changed inputs")
    obs=read(LOCAL/"visible.json");queries=read(LOCAL/"queries.json")
    t=time.perf_counter();answers={}
    with ProcessPoolExecutor(4,initializer=init)as pool:
        for i,(k,r)in enumerate(zip(obs,pool.map(one,[(rows,queries.get(k,[]))for k,rows in obs.items()]),strict=True)):
            answers[k]=r
            if i%50==0:print(i,round(time.perf_counter()-t,1),flush=True)
    print(seal(OUT/"freeze.json",dict(script=sha(__file__),runtime=sha(a.__file__),library=sha(OUT/"library.json"),
          contract=sha(HOME/"studies/DISCOVERY_COST.md"),split=sha(OUT/"split.json"),seconds=time.perf_counter()-t,
          choices=seal(LOCAL/"answers.json",answers))))
if __name__=="__main__":main()
