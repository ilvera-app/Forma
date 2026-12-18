"""Integrated replication with new synthetic layouts on previously evaluated functions."""
from .manifold_trial import episode,pin as previous
from .dimension_engine import learn,execute,fit_code
from .inquiry_map import align,train,join,evidence
from .dimension_data import P as BASE,D as ROOT
from forma.paths import *
from concurrent.futures import ProcessPoolExecutor
import numpy as np,secrets,time,sys,warnings

D=ROOT/"joint"
P=BASE/"joint"
def protocol():
    fs=previous()["jobs"]
    f=D/"protocol.json"
    hashes={n:sha(HOME/"discovery"/(n+".py"))for n in ["end_dimension","dimension_engine","inquiry_map","dimension_mind","coordinates","dimensions"]}
    if not f.exists():
        seal(f,dict(files=hashes,net=sha(BASE/"selector.json"),jobs={n:[d,secrets.randbits(50)]for n,(d,_)in fs.items()},
            criterion="New layouts and seeds. Primary SciPy paired log error of joint vs raw and same-budget balanced portfolio. Previously seen function suite. Strogatz secondary."))
    p=read(f)
    require(p["files"]==hashes and p["net"]==sha(BASE/"selector.json"),"changed")
    return p

def system(n,d,seed):
    e=episode(n,d,seed)
    if isinstance(e,str):return e
    (_,_,y,_),target,_,_=e
    rng=np.random.default_rng(seed+2000)
    if n.startswith("strogatz_"):
        a=np.load(BASE/"extra"/(n+".npy"))
        ids=np.argsort(a[:,0])
        tr=a[rng.choice(ids[:300],80,replace=False)]
        te=a[ids[300:]]
        mu=tr[:,:2].mean(0)
        scale=tr[:,:2].std(0)
        x=(tr[:,:2]-mu)/scale
        q=(te[:,:2]-mu)/scale
    else:
        draw=np.random.default_rng(seed)
        x=draw.uniform(.1,.9,(80,d))
        x[:,0]=draw.uniform(.1,.7,80)
        q=draw.uniform(.1,.9,(200,d))
        q[:,0]=draw.uniform(.7,.9,200)
    rng=np.random.default_rng(seed+70000)
    mix=rng.normal(size=(d,8))/np.sqrt(d)
    scale=rng.uniform(.25,1.25,8)
    kind=rng.integers(0,3,8)
    offset=rng.normal(0,.35,8)
    def sensor(x):
        u=x@mix
        v=np.choose(kind,[u+.18*scale*u**3,np.arcsinh(scale*u)/scale,u+.45*np.tanh(scale*u)])
        return v+offset+rng.normal(0,.0001,v.shape)
    logs=[]
    for mode in rng.permutation(4):
        a,b=[np.stack([rng.choice(col,120)for col in x.T],axis=1)for _ in range(2)]
        for i in range(len(b)):
            count=[1 if rng.random()<.85 else 2,2,d,d][mode]
            keep=rng.choice(d,d-count,replace=False)
            b[i,keep]=a[i,keep]
        logs.append((sensor(a),sensor(b)))
    return logs,sensor(x),y,sensor(q),target

def worker(job):
    n,args=job
    data=system(n,*args)
    if isinstance(data,str):return dict(excluded=data)
    logs,x,y,q,_=data
    counts=np.zeros(4,dtype=int)
    def ask(i,k):
        require(0<=i<4 and k>0 and counts.sum()+k<=120,"budget")
        j=counts[i]
        counts[i]+=k
        return tuple(v[j:j+k].copy()for v in logs[i])
    net=read(BASE/"selector.json")
    with warnings.catch_warnings(record=True)as logs0:
        t=time.perf_counter()
        plan,info,variants=learn(net,x,y,ask)
        fit_ms=(time.perf_counter()-t)*1000
        require(counts.sum()==120,"missing observations")
        balanced=join([(a[:30],b[:30])for a,b in logs])
        c=train(balanced)
        cf=evidence(c,balanced)
        _,b,alternatives=fit_code(net,x,y,align(c,balanced),dict(supported=True))
        # Give balanced allocation its best validation choice without a support veto.
        balanced_plan=alternatives[b["choice"]]
        plans=dict(**variants,joint=plan,balanced=balanced_plan,ungated=variants[min(info["validation"],key=info["validation"].get)])
        results={k:execute(v,q).tolist()for k,v in plans.items()}
        restored=json.loads(canonical(plan))
        begin=time.perf_counter()
        for _ in range(25):again=execute(restored,q)
        replay=(time.perf_counter()-begin)*1000/25
    require(all(np.isfinite(v).all()for v in results.values())and np.allclose(again,results["joint"]),"bad replay")
    return dict(info=info,plan=plan,outputs=results,ms=fit_ms,replay=replay,bytes=len(canonical(plan)),
           balanced_support=cf,counts=counts.tolist(),warnings=sorted(set(str(l.message)for l in logs0)))

def run(p):
    with ProcessPoolExecutor(5)as pool:
        if not (P/"predictions.json").exists():
            seal(P/"predictions.json",dict(zip(p["jobs"],pool.map(worker,p["jobs"].items()),strict=True)))
    seal(D/"lock.json",dict(pin=sha(D/"protocol.json"),outputs=sha(P/"predictions.json")))

def grade(p):
    require(read(D/"lock.json")==dict(pin=sha(D/"protocol.json"),outputs=sha(P/"predictions.json")),"lock")
    answers=read(P/"predictions.json")
    require(set(answers)==set(p["jobs"]),"incomplete")
    ledger={}
    excluded={}
    for n,r in answers.items():
        e=system(n,*p["jobs"][n])
        if isinstance(e,str):
            require(r["excluded"]==e,"excluded")
            excluded[n]=e
            continue
        target=e[-1]
        loss={k:float(np.sqrt(np.mean(((np.array(v)-target)/target.std())**2)))for k,v in r["outputs"].items()}
        ledger[n]=dict(nrmse=loss,**{k:v for k,v in r.items()if k not in ["plan","outputs"]})
    totals={}
    for name in ["software","dynamics"]:
        rows=[r for k,r in ledger.items() if k.startswith("strogatz_")==(name=="dynamics")]
        errors={k:np.array([r["nrmse"][k]for r in rows])for k in rows[0]["nrmse"]}
        totals[name]={}
        for k,v in errors.items():
            diff=np.log10(np.maximum(errors["joint"],1e-8)/np.maximum(v,1e-8))
            ci=np.quantile(np.random.default_rng(763).choice(diff,(10000,len(rows))).mean(1),[.025,.975])
            totals[name][k]=dict(n=len(rows),median=float(np.median(v)),within=int(sum(v<=.1)),ci=ci.tolist())
            print(name,k,round(np.median(v),4),sum(v<=.1),np.round(ci,3))
    seal(D/"scores.json",dict(totals=totals,ledger=ledger,excluded=excluded,lock=sha(D/"lock.json")))
if __name__=="__main__":
    {"run":run,"grade":grade}[sys.argv[1]](protocol())
