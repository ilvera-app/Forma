"""Fresh nonlinear sensor stress plus a separate dynamics benchmark."""
from .coordinate_trial import case,protocol as original
from .dimension_data import P as BASE,D as ROOT
from .manifold import forecast
from forma.paths import *
import numpy as np,sys,warnings,secrets
from concurrent.futures import ProcessPoolExecutor
P=BASE/"nonlinear"
D=ROOT/"nonlinear"

def pin():
    old=original()
    other=read(ROOT/"extra.json")
    f=D/"protocol.json"
    hashes={n:sha(HOME/"discovery"/(n+".py"))for n in ["manifold","manifold_trial","coordinates","coordinate_trial","extra_observations","dimensions","dimension_mind","dimension_data"]}
    if not f.exists():
        seal(f,dict(files=hashes,net=sha(BASE/"selector.json"),extra=other,
            jobs={n:[d,secrets.randbits(50)]for n,d in {**old["funcs"],**dict.fromkeys(other,2)}.items()},
            criterion="Independent seeds on previous software suite. 14 separate unseen dynamics datasets. Primary axis recovery requires correct count and unique Pearson match above .995 on independent samples. Compare to linear. End prediction compare log NRMSE of combined vs raw kernel. All exclusions as in software suite."))
    p=read(f)
    require(p["files"]==hashes and p["extra"]==other and p["net"]==sha(BASE/"selector.json"),"changed")
    return p

def episode(n,d,seed):
    rng=np.random.default_rng(seed+2000)
    if n.startswith("strogatz_"):
        file=BASE/"extra"/(n+".npy")
        require(sha(file)==read(ROOT/"extra.json")[n],"changed")
        a=np.load(file)
        ids=np.argsort(a[:,0])
        train=a[rng.choice(ids[:300],80,replace=False)]
        test=a[ids[300:]]
        mu=train[:,:2].mean(0)
        scale=train[:,:2].std(0)
        x=(train[:,:2]-mu)/scale
        q=(test[:,:2]-mu)/scale
        y=train[:,-1]
        answer=test[:,-1]
        def sample(k):return np.stack([rng.choice(col,k)for col in x.T],axis=1)
    else:
        e=case(n,d,seed)
        if isinstance(e,str):return e
        y,answer=e[0][3],e[1]
        # Replay the argument draws exactly. The sensor layout uses independent randomness.
        draw=np.random.default_rng(seed)
        x=draw.uniform(.1,.9,(80,d))
        x[:,0]=draw.uniform(.1,.7,80)
        q=draw.uniform(.1,.9,(200,d))
        q[:,0]=draw.uniform(.7,.9,200)
        def sample(k):return rng.uniform(.1,.9,(k,d))
    m=rng.standard_normal((d,8))/np.sqrt(d)
    s=rng.uniform(.25,1.25,8)
    kind=rng.integers(0,3,size=8)
    def observe(z):
        u=z@m
        v=np.choose(kind,[u+.18*s*u**3,np.arcsinh(s*u)/s,u+.45*np.tanh(s*u)])
        return v+rng.normal(0,1e-4,v.shape)
    a=sample(100)
    b=a.copy()
    fresh=sample(100)
    for i in range(len(b)):
        idx=rng.choice(d,1 if rng.random()<.75 else 2,replace=False)
        b[i,idx]=fresh[i,idx]
    check=sample(160)
    return ((observe(a),observe(b)),observe(x),y,observe(q)),answer,check,observe(check)

def worker(job):
    n,args=job
    e=episode(n,*args)
    if isinstance(e,str):return dict(excluded=e)
    (pairs,x,y,q),_,_,check=e
    # Calibration and supervised choices finish before the check set is encoded.
    with warnings.catch_warnings(record=True)as logs:
        out,info,_,_=forecast(read(BASE/"selector.json"),pairs,x,y,q)
    from .manifold import lifts,encoding
    z=check/info["scale"]
    code=(z+(lifts(z)*info["weights"]).sum(2))*info["scale"]@info["matrix"]
    plain=check@encoding(pairs)
    require(all(v.shape==(len(q),)and np.isfinite(v).all()for v in out.values()),"invalid")
    return dict(info=info,outputs={k:v.tolist()for k,v in out.items()},linear=plain.tolist(),encoded=code.tolist(),
        warnings=sorted(set(str(l.message)for l in logs)))

def run(p):
    jobs=list(p["jobs"].items())
    with ProcessPoolExecutor(5)as pool:
        if not (P/"predictions.json").exists():
            rows=dict(zip(p["jobs"],pool.map(worker,jobs),strict=True))
            seal(P/"predictions.json",rows)
    seal(D/"lock.json",dict(pin=sha(D/"protocol.json"),outputs=sha(P/"predictions.json")))

def match(x,z):
    if x.shape!=np.shape(z):return 0.
    k=x.shape[1]
    corr=abs(np.corrcoef(x.T,np.asarray(z).T)[:k,k:])
    if len(set(corr.argmax(0)))!=k:return 0.
    return float(corr.max(0).min())

def grade(p):
    require(read(D/"lock.json")==dict(pin=sha(D/"protocol.json"),outputs=sha(P/"predictions.json")),"lock")
    answers=read(P/"predictions.json")
    require(set(answers)==set(p["jobs"]),"coverage")
    ledger={}
    excluded={}
    for n,r in answers.items():
        e=episode(n,*p["jobs"][n])
        if isinstance(e,str):
            require(r["excluded"]==e,"wrong exclusion")
            excluded[n]=e
            continue
        _,target,check,_=e
        loss={k:float(np.sqrt(np.mean(((np.array(v)-target)/target.std())**2)))for k,v in r["outputs"].items()}
        ledger[n]=dict(nrmse=loss,recovery=match(check,r["encoded"]),previous=match(check,r["linear"]),
           chosen=r["info"]["choice"],rank=r["info"]["rank"],warnings=r["warnings"])
    totals={}
    for tag in ["software","dynamics"]:
        rows=[r for k,r in ledger.items() if k.startswith("strogatz_")==(tag=="dynamics")]
        errors={k:np.array([r["nrmse"][k]for r in rows])for k in rows[0]["nrmse"]}
        diff=np.log10(np.maximum(errors["combined"],1e-8)/np.maximum(errors["raw"],1e-8))
        ci=np.quantile(np.random.default_rng(763).choice(diff,(10000,len(rows))).mean(1),[.025,.975])
        report=dict(n=len(rows),median={k:float(np.median(v))for k,v in errors.items()},
          within={k:int(sum(v<=.1))for k,v in errors.items()},log_ci=ci.tolist(),
          recovered=sum(r["recovery"]>.995 for r in rows),before=sum(r["previous"]>.995 for r in rows))
        print(tag,report)
        totals[tag]=report
    seal(D/"scores.json",dict(totals=totals,ledger=ledger,excluded=excluded,lock=sha(D/"lock.json")))
if __name__=="__main__":
    {"run":run,"grade":grade}[sys.argv[1]](pin())
