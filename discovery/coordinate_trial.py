"""Opaque software probes. The learner never receives a library, names or arguments."""
from forma.paths import *
from .dimension_data import P as OLD
from .coordinates import solve
from scipy import special
import scipy, numpy as np,sys,warnings,secrets
from concurrent.futures import ProcessPoolExecutor
P=STATE/"dimensions"/"sensors"
D=HOME/"results/dimensions/sensors"

def protocol():
    fs={k:v.nin for k,v in vars(special).items()if isinstance(v,np.ufunc) and not k.startswith("_")
          and v.nout==1 and 2<=v.nin<=5 and "d"*v.nin+"->d"in v.types}
    hashes={n:sha(HOME/"discovery"/(n+".py"))for n in ["coordinates","coordinate_trial","dimension_mind","dimensions"]}
    f=D/"protocol.json"
    if not f.exists():
        seal(f,dict(funcs=fs,seeds={k:secrets.randbits(48)for k in fs},scipy=scipy.__version__,
             files=hashes,net=sha(OLD/"selector.json"),criterion=
             "80 labels, 80 unlabeled event pairs per layout. Test last quarter of argument one. Keep finite nonconstant bounded cases. Primary paired log10 NRMSE of events vs PCA and shuffled. Also <=10%, axis recovery, ordinary predictors."))
    p=read(f)
    require(p["files"]==hashes and p["funcs"]==fs and p["scipy"]==scipy.__version__ and
            p["net"]==sha(OLD/"selector.json"),"changed")
    return p

def case(n,d,seed):
    rng=np.random.default_rng(seed)
    train=rng.uniform(.1,.9,(80,d))
    train[:,0]=rng.uniform(.1,.7,80)
    test=rng.uniform(.1,.9,(200,d))
    test[:,0]=rng.uniform(.7,.9,200)
    with warnings.catch_warnings(),np.errstate(all="ignore"):
        warnings.simplefilter("ignore")
        result=getattr(special,n)(*np.vstack([train,test]).T)
    if not np.isfinite(result).all() or abs(result).max()>1e8:return "nonfinite or unbounded"
    if min(result[:80].std(),result[80:].std())<1e-8:return "negligible variation"
    def mixer():
        return rng.standard_normal((d,8))/np.sqrt(d)
    m=mixer()
    changed=bool(rng.integers(2))
    new=mixer() if changed else m
    def observe(v,mix):
        return v@mix+rng.normal(0,1e-4,(len(v),8))
    def interventions(mix):
        before=rng.uniform(.1,.9,(80,d))
        after=before.copy()
        for row in after:
            j=rng.choice(d,1 if rng.random()<.75 else 2,replace=False)
            row[j]=rng.uniform(.1,.9,len(j))
        return observe(before,mix),observe(after,mix)
    data=interventions(m),interventions(new),observe(train,new),result[:80],observe(test,new)
    return data,result[80:],new,changed

def worker(job):
    n,d,seed=job
    episode=case(n,d,seed)
    if isinstance(episode,str):return dict(excluded=episode)
    data,_,_,_=episode
    with warnings.catch_warnings(record=True)as logs:
        out,info=solve(read(OLD/"selector.json"),*data)
    require(all(v.shape==(200,)and np.isfinite(v).all()for v in out.values()),"invalid")
    return dict(info=info,outputs={k:v.tolist()for k,v in out.items()},warnings=sorted(set(str(l.message)for l in logs)))

def run(p):
    jobs=[(n,d,p["seeds"][n])for n,d in p["funcs"].items()]
    with ProcessPoolExecutor(5)as pool:
        if not (P/"predictions.json").exists():
            rows=dict(zip(p["funcs"],pool.map(worker,jobs),strict=True))
            seal(P/"predictions.json",rows)
    seal(D/"lock.json",dict(pin=sha(D/"protocol.json"),outputs=sha(P/"predictions.json")))

def grade(p):
    require(read(D/"lock.json")==dict(pin=sha(D/"protocol.json"),outputs=sha(P/"predictions.json")),"lock")
    answers=read(P/"predictions.json")
    require(set(answers)==set(p["funcs"]),"incomplete")
    ledger={}
    excluded={}
    for n,r in answers.items():
        e=case(n,p["funcs"][n],p["seeds"][n])
        if isinstance(e,str):
            require(r["excluded"]==e,"wrong exclusion")
            excluded[n]=e
            continue
        _,target,mix,changed=e
        effect=abs(mix@r["info"]["encoder"])
        top=effect.argmax(0)
        purity=effect.max(0)/(effect.sum(0)+1e-30)
        recovered=bool(len(top)==len(set(top))==len(mix)and purity.min()>.98)
        loss={k:float(np.sqrt(np.mean(((np.array(v)-target)/target.std())**2)))for k,v in r["outputs"].items()}
        ledger[n]=dict(nrmse=loss,recovered=recovered,changed=changed,purity=float(purity.min()),**r["info"],warnings=r["warnings"])
    totals={}
    err=lambda arm:np.array([r["nrmse"][arm]for r in ledger.values()])
    for k in next(iter(ledger.values()))["nrmse"]:
        a=err(k)
        delta=np.log10(np.maximum(err("events"),1e-8)/np.maximum(a,1e-8))
        ci=np.quantile(np.random.default_rng(763).choice(delta,(10000,len(a))).mean(1),[.025,.975])
        totals[k]=dict(median=float(np.median(a)),within10=int(sum(a<=.1)),within1=int(sum(a<=.01)),
            wins_events=int(sum(err("events")<a)),mean_log=float(delta.mean()),ci=ci.tolist())
        print(k,round(np.median(a),4),sum(a<=.1),sum(a<=.01),np.round(ci,3))
    print("kept",len(ledger),"excluded",len(excluded),"recovered",sum(r["recovered"]for r in ledger.values()))
    seal(D/"scores.json",dict(ledger=ledger,excluded=excluded,totals=totals,lock=sha(D/"lock.json")))

if __name__=="__main__":
    {"run":run,"grade":grade}[sys.argv[1]](protocol())
