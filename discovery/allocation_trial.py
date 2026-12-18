"""Isolation trial. Cross acquisition schedule with filtering at fixed cost."""
from .inquiry_trial import episode,GROUPS
from .inquiry_map import evidence,train,align,join
from .manifold_trial import match
from .dimension_data import P as BASE,D as ROOT
from forma.paths import *
import numpy as np,secrets,sys
from concurrent.futures import ProcessPoolExecutor
P=BASE/"allocation"
D=ROOT/"allocation"

def protocol():
    f=D/"protocol.json"
    files={n:sha(HOME/"discovery"/(n+".py"))for n in ["inquiry_trial","allocation_trial","manifold_trial","inquiry_map","coordinates"]}
    if not f.exists():
        seal(f,dict(files=files,jobs=[[k,secrets.randbits(51)]for k in GROUPS for _ in range(64)],
            criterion="Primary all informative layouts. Adaptive filtered vs uniform filtered, then unfiltered comparison. 120 pairs. Full unique absolute correlations above .995."))
    p=read(f)
    require(p["files"]==files,"changed")
    return p

def policy(ask,adaptive):
    n=12 if adaptive else 30
    pilot=[ask(i,n)for i in range(4)]
    initial=train(join(pilot))
    selected=int(np.argmax([evidence(initial,p)for p in pilot]))
    subset=pilot[selected]
    if adaptive:
        extra=ask(selected,72)
        subset=join([subset,extra])
        pilot.append(extra)
    pooled=join(pilot)
    encoder=train(pooled) if adaptive else initial
    return selected,align(encoder,subset),align(encoder,pooled)

def worker(job):
    logs,test,_,_=episode(*job)
    results={}
    for arm in ["adaptive","uniform"]:
        counts=np.zeros(4,dtype=int)
        def ask(i,n):
            require(0<=i<4 and n>0 and counts.sum()+n<=120,"budget")
            j=counts[i]
            counts[i]+=n
            return tuple(v[j:j+n].copy()for v in logs[i])
        i,f,g=policy(ask,arm=="adaptive")
        require(counts.sum()==120,"missing")
        results[arm]=dict(selected=i,filtered=f(test).tolist(),pooled=g(test).tolist())
    return results

def run(p):
    with ProcessPoolExecutor(5)as pool:
        if not (P/"predictions.json").exists():seal(P/"predictions.json",list(pool.map(worker,p["jobs"],chunksize=2)))
    seal(D/"lock.json",dict(pin=sha(D/"protocol.json"),outputs=sha(P/"predictions.json")))

def grade(p):
    require(read(D/"lock.json")==dict(pin=sha(D/"protocol.json"),outputs=sha(P/"predictions.json")),"lock")
    ledger=[]
    for job,r in zip(p["jobs"],read(P/"predictions.json"),strict=True):
        _,_,x,mode=episode(*job)
        scores={a+"_"+k:int(match(x,v[k])>.995)for a,v in r.items()for k in ["filtered","pooled"]}
        ledger.append(dict(scores=scores,group=job[0]))
    totals={}
    for g in GROUPS+["informative"]:
        rows=[r["scores"]for r in ledger if r["group"]==g or g=="informative"and r["group"]!="unavailable"]
        diff=np.array([v["adaptive_filtered"]-v["uniform_filtered"]for v in rows])
        ci=np.quantile(np.random.default_rng(128).choice(diff,(10000,len(rows))).mean(1),[.025,.975])
        totals[g]=dict(**{a:sum(v[a]for v in rows)for a in rows[0]},ci=ci.tolist())
        print(g,totals[g])
    seal(D/"scores.json",dict(ledger=ledger,totals=totals,lock=sha(D/"lock.json")))
if __name__=="__main__":
    {"run":run,"grade":grade}[sys.argv[1]](protocol())
