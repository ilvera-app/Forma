"""Post-hoc uncertainty, memory control and label-free invariance audit."""
from .concept_lifetime import *
from .concept_fit import DEST
def interval(d):
    x=np.array(d)
    means=x[np.random.default_rng(3289).integers(len(x),size=(10000,len(x)))].mean(1)
    return dict(delta=float(x.mean()),ci=np.quantile(means,[.025,.975]).tolist(),units=len(x))
def same_memory():
    pin=design()
    files=read(T/"lock.json")
    ledger=[]
    hits=Counter()
    for i,h in files.items():
        f=P/f"{i}.json"
        require(sha(f)==h,"prediction changed")
        rows=read(f)["records"]
        old=None
        scores=defaultdict(list)
        for j,row in enumerate(rows):
            batch=[episode(s,j)for s in pin["seeds"][int(i):int(i)+8]]
            x,y,r,start=[np.stack(a)for a in zip(*(t[0]for t in batch))]
            matched=classical("matched_kernel",x,y,r,start,old)
            model=classical("kernel",x,y,r,start,None)
            retained=row["adaptive"]["info"]["retained"]
            old=x,y
            for k,(_,step,rate)in enumerate(batch):
                plans={a:entry["plan"][k]for a,entry in row.items()}
                plans["same_gate_kernel"]=matched[k]if retained[k]else model[k]
                for arm,(a,b)in plans.items():
                    mid=step(np.r_[start[k],A[a]][None])
                    end=step(np.r_[mid[0],A[b]][None])
                    ok=int(rate(mid)[0,1]>0 and (rate(end)>0).all())
                    hits[arm]+=ok
                    scores[arm].append(ok)
        for k in range(8):
            ledger.append({arm:float(np.mean(v[k::8]))for arm,v in scores.items()})
    orig=read(T/"scores.json")["stats"]
    for arm in ARMS:require(hits[arm]==orig[arm]["solved"],"rollout mismatch")
    return dict(hits=hits,paired={k:interval([v["adaptive"]-v[k]for v in ledger])for k in hits if k!="adaptive"})
def main():
    lifetime=same_memory()
    d=read(DEST/"joint_eval/scores.json")
    require(d["lock"]==sha(DEST/"joint_eval/lock.json"),"lock")
    groups=[k for k in d["stats"]if k!="random"]
    def scores(a):return np.array([d["ledger"][k+"/"+a]for k in groups]).flatten()
    effects={a:interval(scores("joint")-scores(a))for a in ["direct","previous","kernel","chain","8","16"]}
    t=read(DEST/"joint_eval/scores.json")["systems"]
    print(lifetime,effects)
    seal(DEST/"audit.json",dict(lifetime=lifetime,decisions=effects,software_n=sum(v["n"]for v in t.values()),source=sha(__file__)))
if __name__=="__main__":main()
