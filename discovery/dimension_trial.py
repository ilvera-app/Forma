"""Data owner, immutable trial and held-out evaluation. No formula metadata."""
from .dimension_data import P,D
from .dimension_mind import lessons,train_network,reason
from forma.paths import *
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import sys, io

def group(n):
    if n.startswith("feynman_I_"):return "training"
    return "transfer" if n.startswith("feynman_")else "other"

def protocol():
    src={k:sha(HOME/"discovery"/(k+".py")) for k in
         ["dimensions","dimension_mind","dimension_data","dimension_trial"]}
    v=read(P/"manifest.json")
    require(set(v)==set(read(D/"inventory.json")),"missing")
    seal(D/"protocol.json",dict(files=src,manifest=sha(P/"manifest.json"),inventory=sha(D/"inventory.json"),
        criterion="Primary 68 transfer tasks. Edge NRMSE <= 0.01. Revised active vs random shallow and same-budget conventional. Report paired dataset bootstrap and 1e-6 threshold. Also IID and unrelated results.",
        partition={g:[n for n in v if group(n)==g]for g in ["training","transfer","other"]},
        access="60 initial observations and 20 unique pool labels per policy. Split by one randomized column, with top 25% reserved for edge. IID from lower part."))
    return v

def data(n,rep):
    path=P/"raw"/(n+".npz")
    require(sha(path)==read(D/"inventory.json")[n],"changed data")
    a=np.load(path)["rows"]
    rng=np.random.default_rng(read(P/"manifest.json")[n]+rep)
    a=a[rng.permutation(len(a))]
    x=a[:,:-1][:,rng.permutation(a.shape[1]-1)]
    y=a[:,-1]
    # Split on inputs alone. Prefer a coordinate with many distinct values.
    j=next(j for j in range(x.shape[1])if len(np.unique(x[:,j]))>=20)
    cutoff=np.quantile(x[:,j],.75)
    edge=np.flatnonzero(x[:,j]>cutoff)[:256]
    inside=np.flatnonzero(x[:,j]<=cutoff)
    require(len(edge)>=50 and len(inside)>=300,"split")
    obs,pool,iid=inside[:60],inside[60:220],inside[220:476]
    test=np.r_[edge,iid]
    return (x[obs],y[obs],x[pool],y[pool],x[test]),y[test],len(edge)

def learn(n):
    require(group(n)=="training","training split")
    samples=[]
    for i in range(5):
        (x,y,p,t,q),answer,end=data(n,i)
        samples.extend(lessons(np.vstack([x,p[:20]]),np.r_[y,t[:20]],q[:end],answer[:end]))
    return samples

def predict(n):
    require(group(n)!="training","test split")
    net=read(P/"selector.json")
    (x,y,p,t,q),_,_=data(n,0)
    paid={}
    def ask(tag,picks):
        require(tag in ("active","random")and tag not in paid and len(set(picks))==len(picks)==20
            and min(picks)>=0 and max(picks)<len(p),"exceeded observations")
        paid[tag]=picks.tolist()
        return t[picks].copy()
    outputs,models,meta=reason(net,x.copy(),y.copy(),p.copy(),ask,q.copy())
    require(all(v.shape==(len(q),)and np.isfinite(v).all()for v in outputs.values()),"invalid")
    return dict(paid=paid,outputs={k:v.tolist()for k,v in outputs.items()},models=models,meta=meta)

def run():
    v=protocol()
    with ProcessPoolExecutor(5)as pool:
        if not (P/"selector.json").exists():
            samples=sum(pool.map(learn,[n for n in v if group(n)=="training"]),[])
            net=train_network(samples)
            seal(P/"selector.json",dict(**net,count=len(samples)))
            print("trained",len(samples),flush=True)
        seal(D/"model.json",dict(protocol=sha(D/"protocol.json"),weights=sha(P/"selector.json")))
        names=[n for n in v if group(n)!="training"]
        if not (P/"answers.json").exists():
            rows=dict(zip(names,pool.map(predict,names),strict=True))
            seal(P/"answers.json",rows)
        seal(D/"lock.json",dict(model=sha(D/"model.json"),predictions=sha(P/"answers.json")))
        print("locked",len(names),flush=True)

def grade():
    v=protocol()
    require(read(D/"model.json")==dict(protocol=sha(D/"protocol.json"),weights=sha(P/"selector.json")),"model")
    require(read(D/"lock.json")==dict(model=sha(D/"model.json"),predictions=sha(P/"answers.json")),"lock")
    records=read(P/"answers.json")
    require(set(records)=={n for n in v if group(n)!="training"},"coverage")
    ledger={}
    for n,r in records.items():
        (_,_,_,_,q),y,end=data(n,0)
        row={}
        for tag,i in [("edge",slice(0,end)),("iid",slice(end,None))]:
            s=max(1e-20,float(y[i].std()))
            row[tag]={k:float(np.sqrt(np.mean(((np.array(p)[i]-y[i])/s)**2)))for k,p in r["outputs"].items()}
        ledger[n]=dict(**row,meta=r["meta"],model=r["models"]["active_revised"])
    totals={}
    for g in ("transfer","other"):
        rows=[r for n,r in ledger.items()if group(n)==g]
        for tag in ("edge","iid"):
            scores={arm:np.array([r[tag][arm]for r in rows])for arm in rows[0][tag]}
            report={}
            for arm,a in scores.items():
                diff=(scores["active_revised"]<=.01).astype(int)-(a<=.01).astype(int)
                ci=np.quantile(np.random.default_rng(216).choice(diff,(10000,len(a))).mean(1),[.025,.975])
                report[arm]=dict(n=len(a),within=int(sum(a<=.01)),tight=int(sum(a<=1e-6)),
                    median=float(np.median(a)),paired_ci=ci.tolist())
            totals[g+"/"+tag]=report
            print(g,tag,[(k,v["within"],v["tight"],round(v["median"],5))for k,v in report.items()
                if k in ["initial","active_revised","random_recursive","active_recursive","random_shallow","kernel","trees"]])
    seal(D/"scores.json",dict(totals=totals,ledger=ledger,lock=sha(D/"lock.json")))

if __name__=="__main__":
    {"run":run,"grade":grade}[sys.argv[1]]()
