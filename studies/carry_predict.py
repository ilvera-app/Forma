"""Run one time point per process. No future observation file is loaded."""
from concurrent.futures import ProcessPoolExecutor
import time,sys,warnings,os
from forma import carry,unified
from forma.paths import *
from .carry_data import OUT,LOCAL

def init():
    global agent,stamp
    warnings.filterwarnings("ignore")
    agent=unified.Student()
    stamp=carry.version()

def work(data):
    k,rows,history=data
    out={};times={}
    modes=list(carry.POLICIES)
    j=int(k[:5],16)%len(modes)
    for mode in modes[j:]+modes[:j]:
        if history is None and out:
            first=next(iter(out))
            ref=out[first]
            # At the first step, inputs and all parameters are identical.
            state=dict(ref["state"],policy=mode)
            if mode=="build":
                terms=[carry.c.Term.read(z)for z in state["live"]]
                state.update(pieces=[v.code for v in carry.fragments(terms,[])])
            else:state.update(pieces=[])
            out[mode]=dict(ref,state=state)
            times[mode]=times[first]
            continue
        prev=None if history is None or mode=="scratch"else history[mode]["state"]
        started=time.perf_counter()
        out[mode]=carry.step(agent,k,rows,mode,prev,stamp)
        times[mode]=time.perf_counter()-started
    return out,times

def run(step,source=LOCAL,results=OUT):
    pin=read(results/"split.json")
    visible=source/f"visible-{step}.json"
    require(sha(visible)==pin["shown"][str(step)],"Changed observations")
    tasks=read(visible);history={}
    if step>2:
        f=source/f"states-{step//2}.json"
        before=read(results/f"freeze-{step//2}.json")
        require(before["choices"]==sha(f)and before["stamp"]==carry.version(),"Modified state")
        history=read(f)
        require(set(history)==set(tasks),"Scope")
    start=time.perf_counter()
    answers={};durations={}
    with ProcessPoolExecutor(4,initializer=init)as pool:
        for i,(k,(a,t))in enumerate(zip(tasks,pool.map(work,[(k,v,history.get(k))for k,v in tasks.items()]),strict=True)):
            answers[k]=a;durations[k]=t
            if i%40==0:print(step,i,round(time.perf_counter()-start,1),flush=True)
    print(seal(results/f"freeze-{step}.json",dict(stamp=carry.version(),runner=sha(__file__),contract=sha(results/"split.json"),
          pid=os.getpid(),times=durations,elapsed=time.perf_counter()-start,choices=seal(source/f"states-{step}.json",answers))))
if __name__=="__main__":run(int(sys.argv[1]))
