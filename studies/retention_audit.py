"""Independent paired audit. Resample whole histories to preserve temporal dependence."""
from collections import defaultdict,Counter
import numpy as np
from forma.paths import *
from . import retention_owner as relations,trace_owner as trace,compile_owner as confirm,portfolio_owner as pressure


def compare(rows,a,b):
    episodes=defaultdict(list)
    for r in rows:episodes[r["session"]].append(r["rows"])
    def counts(data):
        x=[r[a]for r in data]
        y=[r[b]for r in data]
        return [sum(r["status"]=="exact" for r in x)-sum(r["status"]=="exact" for r in y),
            sum(r["wall"]for r in x),sum(r["wall"]for r in y),len(data)]
    stats=np.asarray([counts(v)for v in episodes.values()],dtype=float)
    rng=np.random.default_rng(4130302)
    agg=stats[rng.integers(len(stats),size=(10000,len(stats)))].sum(1)
    def interval(x):return [round(float(z),3) for z in np.quantile(x,[.025,.975])]
    x,y=[r["rows"][a]for r in rows],[r["rows"][b]for r in rows]
    return dict(reference=b,challenger=a,n=len(rows),
        lost=sum(i["status"]!="exact" and j["status"]=="exact"for i,j in zip(x,y)),
        new_wrong=sum(i["status"]=="wrong" and j["status"]!="wrong"for i,j in zip(x,y)),
        gained=sum(i["status"]=="exact" and j["status"]!="exact"for i,j in zip(x,y)),
        time_ratio=round(float(stats[:,1].sum()/stats[:,2].sum()),4),
        time_interval=interval(agg[:,1]/agg[:,2]),
        accuracy_points_interval=interval(100*agg[:,0]/agg[:,3]),
        faster_histories=int((stats[:,1]<stats[:,2]).sum()),histories=len(stats))


def aggregate(rows,arm):
    items=[x["rows"][arm]for x in rows]
    c=Counter(x["status"]for x in items)
    return dict(c,n=len(items),ms=round(sum(x["wall"]for x in items)/len(items)/1e6,3),
                probes=sum(x.get("probes",x.get("queries"))for x in items),
                actions=sum(x.get("steps",0)for x in items),
                routes=Counter(x["route"]for x in items))


def audit(o):
    folder=o.OUT
    lock=read(folder/"before.json")
    require(lock["sources"]==o.sources(),"Sources changed")
    for f,h in read(folder/"lock.json").items():require(sha(folder/f)==h,"Changed transcript")
    data=read(folder/"scores.json")
    warm=lock.get("warmup",0)
    cases=[x for x in data if x["trial"]>=warm]
    arm="learned"
    refs=[a for a in ("frozen","fifo","lru","lfu","all") if a in o.ARMS]
    summary=read(folder/"summary.json")["all"]
    for a in o.ARMS:
        calc=aggregate(cases,a)
        require(all(summary[a].get(k,0)==calc.get(k,0)for k in ("exact","wrong","held")),"Bad totals")
    comparisons={a:compare(cases,arm,a)for a in refs}
    stages=[]
    for j in range(0,(max(x["trial"]for x in cases)+1-warm),12 if not warm else 10):
        subset=[x for x in cases if j<=x["trial"]-warm<j+(12 if not warm else 10)]
        stages.append({a:aggregate(subset,a)for a in o.ARMS})
    result=dict(paired=comparisons,stages=stages,including_warmup={a:aggregate(data,a)for a in o.ARMS},
        transcript=sha(folder/"lock.json"),summary=sha(folder/"summary.json"),scores=sha(folder/"scores.json"),
        source=sha(__file__))
    seal(folder/"paired.json",result)
    print(folder.name,comparisons["frozen"])
    if o is pressure:
        print(comparisons["lru"])
        print([(r["learned"]["routes"].get("specialized",0),r["learned"]["ms"],r["frozen"]["ms"])for r in stages])


if __name__=="__main__":
    for o in (relations,trace,confirm,pressure):audit(o)
