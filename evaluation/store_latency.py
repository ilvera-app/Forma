"""Independent timing of a single store. Exclude loading and fixture setup."""
from evaluation.experience_live import *
from discovery.parallel_worlds import ParallelWorlds
from evaluation.experience_stream import additional
def stats(v):
    return dict(n=len(v),median_ms=float(np.median(v))*1000,p90_ms=float(np.quantile(v,.9))*1000)
def measure():
    torch.set_num_threads(1)
    engine=ParallelWorlds()
    engine.choose(*case("spatial",8800)[0])
    timings={}
    for budget in (0,96,512):
        durations=[]
        actual=[]
        for k,seed in read(D.parent/"batch-design.json")["jobs"][::16]:
            visible,fn=owner(k,seed)
            t=time.perf_counter()
            out=engine.choose(*visible,observe=fn,budget=budget)
            durations.append(time.perf_counter()-t)
            actual.append(out["index"])
        timing=stats(durations)
        if budget:
            replay=read(P.parent/"batch-pred.json")[f"neural{budget}"][::16]
            timing["identical"]=sum(j==r[0]for j,r in zip(actual,replay,strict=True))
        timings[str(budget)]=timing
    measurements=[]
    first=[]
    examples={}
    for name,i in read(D.parent/"stream/design.json")["systems"][::5]:
        t=time.perf_counter()
        group=[(*x,y)for k in range(3,7)for x,y in [additional(name,i,(0,128),k)]]
        first.append(time.perf_counter()-t)
        examples[str(i)]=group
        t=time.perf_counter()
        engine.update(str(i),group,steps=128)
        measurements.append(time.perf_counter()-t)
    timings["collect512"]=stats(first)
    timings["single512"]=stats(measurements)
    second=ParallelWorlds()
    t=time.perf_counter()
    second.update_many(examples)
    timings["batched512"]=dict(n=len(examples),total_ms=(time.perf_counter()-t)*1000)
    print(timings)
    save(D/"latency.json",dict(files=sha(__file__),timings=timings))
if __name__=="__main__":measure()
