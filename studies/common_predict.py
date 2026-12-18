"""Freeze a complete mixed cohort. Workers never load names, metadata or reference programs."""
from concurrent.futures import ProcessPoolExecutor
from .common_sources import *
from forma import focus,unified as system
from .focus_sources import LOCAL as PAST,OUT as PROOF
import time,sys,warnings

def init():
    global agent,previous
    warnings.filterwarnings("ignore")
    agent=system.Student()
    previous=focus.load(PAST,PROOF)

def solve(rows):
    t=time.perf_counter()
    r=agent.compare(rows)
    now=time.perf_counter()
    old=focus.infer(rows,previous)
    src=old["programs"][old["order"][0]]if old["order"]else None
    r.update(old=dict(text=src)if src else None,old_cost=old["used"],seconds=now-t,old_seconds=time.perf_counter()-now)
    return r

def main(mode):
    source=LOCAL/"visible.json"
    require(sha(source)==read(OUT/"external.json")["visible"],"Changed inputs")
    obs=read(source)
    if mode=="assisted":
        require(sha(LOCAL/"extra.json")==read(OUT/"extra.json")["data"],"Different replies")
        obs={k:obs[k]+rows for k,rows in read(LOCAL/"extra.json").items()}
    else:obs={k:r for k,r in obs.items()if len(r)==(1 if mode=="single"else 2)}
    t=time.perf_counter();answers={}
    pin=dict(script=sha(__file__),engine=sha(system.__file__),model=sha(OUT/"selector.json"),
           source=sha(OUT/"external.json"),input=key(obs))
    with ProcessPoolExecutor(4,initializer=init)as pool:
        for i in range(0,len(obs),100):
            batch=list(obs)[i:i+100]
            f=LOCAL/f"{mode}-batch-{i}.json"
            if f.exists():
                require(read(f)["pin"]==pin,"Changed partial run")
                values=read(f)["values"]
            else:
                values=dict(zip(batch,pool.map(solve,[obs[k]for k in batch]),strict=True))
                seal(f,dict(pin=pin,values=values))
            answers.update(values)
            print(mode,len(answers),round(time.perf_counter()-t,1),flush=True)
    require(set(obs)==set(answers),"Incomplete submission")
    print(seal(OUT/f"{mode}-freeze.json",dict(pin,elapsed=time.perf_counter()-t,
          answers=seal(LOCAL/f"{mode}.json",answers))))
if __name__=="__main__":main(sys.argv[1])
