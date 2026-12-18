"""Induce trace macros in isolated workers, deterministically combine and check each witness."""
from concurrent.futures import ProcessPoolExecutor
from time import perf_counter
from forma import discover as d
from .discovery_sources import *

def lesson(item):
    i,rows=item
    return i,d.induce(rows)

def train():
    pin=read(OUT/"fit.json")
    require(pin["data"]==sha(LOCAL/"fit.json"),"Changed training")
    tasks=read(LOCAL/"fit.json")
    def run(fn):
        t=perf_counter()
        answers=dict(fn(lesson,tasks.items()))
        model=d.consolidate({k:v[0]for k,v in answers.items()})
        return model,answers,perf_counter()-t
    timings={}
    with ProcessPoolExecutor(4)as pool:
        for label,fn in [("cold",pool.map),("serial",map),("warm",pool.map)]:
            model,logs,duration=run(fn)
            timings[label]=duration
            print(label,duration,len(model),flush=True)
            if label=="cold":frozen=key([model,logs])
            else:require(key([model,logs])==frozen,"Parallel fit drift")
    for item in model:
        for k,r,i,path in item["proof"]:
            require(d.template(path)==item["ops"],"Lost binding")
            effects=[d.execute([(i,path)],x)for x,y in tasks[k]]
            require(len(set(effects))>=2 and all(v and v in y for v,(x,y)in zip(effects,tasks[k])),"Proof")
    print([(a["ops"],a["support"])for a in model[:6]])
    print(seal(OUT/"library.json",dict(data=sha(OUT/"fit.json"),script=sha(__file__),engine=sha(d.__file__),
        timings=timings,n=len(tasks),learned=len(model),attempts=sum(z[1]["attempts"]for z in logs.values()),
        logs=seal(LOCAL/"traces.json",logs),weights=seal(LOCAL/"library.json",model))))
if __name__=="__main__":train()
