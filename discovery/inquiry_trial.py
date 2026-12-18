"""Independent reset experiment. Modes are anonymous, costs equal."""
from .dimension_data import P as BASE,D as ROOT
from .inquiry_map import investigate,train,align,join,Code
from .manifold import calibrate
from .manifold_trial import match
from forma.paths import *
import numpy as np,secrets,sys
from concurrent.futures import ProcessPoolExecutor
P=BASE/"inquiry"
D=ROOT/"inquiry"
GROUPS=["ordinary","offset","six","unavailable"]

def protocol():
    f=D/"protocol.json"
    files={n:sha(HOME/"discovery"/(n+".py"))for n in ["manifold","manifold_trial","inquiry_map","inquiry_trial","coordinates"]}
    if not f.exists():
        seal(f,dict(files=files,jobs=[[k,secrets.randbits(51)]for k in GROUPS for _ in range(64)],
            criterion="120 pairs per arm. Full recovery unique absolute correlation >.995 for every factor. Count unsupported predictions and all failures. Test evidence when no informative mode exists."))
    p=read(f)
    require(p["files"]==files,"changed")
    return p

def episode(k,seed):
    rng=np.random.default_rng(seed)
    d=6 if k=="six"else 3
    w=2*d+2
    mix=rng.normal(size=(d,w))/np.sqrt(d)
    scale=rng.uniform(.25,1.25,w)
    kind=rng.integers(0,3,w)
    offset=rng.normal(0,.35,w)if k=="offset"else 0.
    def sensor(x):
        u=x@mix
        v=np.choose(kind,[u+.18*scale*u**3,np.arcsinh(scale*u)/scale,u+.45*np.tanh(scale*u)])
        return v+offset+rng.normal(0,.0001,v.shape)
    modes=rng.permutation(4)
    logs=[]
    for mode in modes:
        a=rng.uniform(.05,1,(120,d))
        other=rng.uniform(.05,1,(120,d))
        b=a.copy()
        for i in range(len(b)):
            count=[1 if rng.random()<.85 else 2,2,d,d][mode]
            if k=="unavailable":count=d
            j=rng.choice(d,count,replace=False)
            b[i,j]=other[i,j]
        logs.append((sensor(a),sensor(b)))
    test=rng.uniform(.05,1,(256,d))
    return logs,sensor(test),test,int(np.argmin(modes))

def worker(job):
    logs,test,_,_=episode(*job)
    counts=np.zeros(4,dtype=int)
    def ask(i,n):
        require(0<=i<4 and n>0 and counts.sum()+n<=120,"budget")
        j=counts[i]
        counts[i]+=n
        return tuple(v[j:j+n].copy()for v in logs[i])
    code,info=investigate(ask)
    require(counts.sum()==120,"under budget")
    balanced=join([(a[:30],b[:30])for a,b in logs])
    matched=align(train(balanced),balanced)
    cold,_=calibrate(balanced)
    require(np.allclose(code(test),Code.load(code.export())(test)),"replay")
    return dict(info=info,counts=counts.tolist(),adaptive=code(test).tolist(),balanced=matched(test).tolist(),
          older=cold(test).tolist(),params=code.export())

def run(p):
    with ProcessPoolExecutor(5)as pool:
        if not (P/"predictions.json").exists():seal(P/"predictions.json",list(pool.map(worker,p["jobs"],chunksize=2)))
    seal(D/"lock.json",dict(pin=sha(D/"protocol.json"),outputs=sha(P/"predictions.json")))

def grade(p):
    require(read(D/"lock.json")==dict(pin=sha(D/"protocol.json"),outputs=sha(P/"predictions.json")),"lock")
    ledger=[]
    for job,r in zip(p["jobs"],read(P/"predictions.json"),strict=True):
        _,_,x,mode=episode(*job)
        scores={a:match(x,r[a])for a in ["adaptive","balanced","older"]}
        ledger.append(dict(scores=scores,group=job[0],found=job[0]!="unavailable"and mode==r["info"]["selected"],**r["info"]))
    totals={}
    for k in GROUPS:
        rows=[r for r in ledger if r["group"]==k]
        v={a:sum(r["scores"][a]>.995 for r in rows)for a in ["adaptive","balanced","older"]}
        v.update(selected=sum(r["found"]for r in rows),supported=sum(r["supported"]for r in rows),
                 incorrect_supported=sum(r["supported"]and r["scores"]["adaptive"]<=.995 for r in rows))
        print(k,v)
        totals[k]=v
    seal(D/"scores.json",dict(ledger=ledger,totals=totals,lock=sha(D/"lock.json")))
if __name__=="__main__":
    {"run":run,"grade":grade}[sys.argv[1]](protocol())
