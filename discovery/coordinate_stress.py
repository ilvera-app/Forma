"""Independent geometry stress. No training, no targets, no symbolic regression."""
from .manifold import calibrate,encoding
from .manifold_trial import match
from .dimension_data import D as ROOT,P as STATE0
from forma.paths import *
import numpy as np,secrets,sys
from concurrent.futures import ProcessPoolExecutor
P=STATE0/"stress"
D=ROOT/"stress"
GROUPS=["small","more","many","noise","offset","dense","shuffle","few","unfamiliar","linear"]

def protocol():
    f=D/"protocol.json"
    files={n:sha(HOME/"discovery"/(n+".py"))for n in ["manifold","coordinate_stress","coordinates","manifold_trial"]}
    if not f.exists():
        seal(f,dict(files=files,seeds=[secrets.randbits(51)for _ in range(48)],
             conditions=GROUPS,criterion="All axes independently above absolute correlation .995 with unique correspondence. No dropped cases. Same source draws per seed across small layouts."))
    p=read(f)
    require(p["files"]==files and p["conditions"]==GROUPS,"changed")
    return p

def draw(k,seed):
    rng=np.random.default_rng(seed)
    d={"more":6,"many":10}.get(k,3)
    w=2*d+2
    m=rng.normal(size=(d,w))/np.sqrt(d)
    scale=rng.uniform(.25,1.25,w)
    kind=rng.integers(0,3,w)
    offset=rng.normal(0,.35,w)
    a=rng.uniform(.05,1,(100,d))
    alt=rng.uniform(.05,1,(100,d))
    b=a.copy()
    for i in range(len(b)):
        js=rng.choice(d,1 if rng.random()<.75 else 2,replace=False)
        b[i,js]=alt[i,js]
    if k=="dense":b=alt
    x=rng.uniform(.05,1,(256,d))
    def observe(z):
        u=z@m
        v=np.choose(kind,[u+.18*scale*u**3,np.arcsinh(scale*u)/scale,u+.45*np.tanh(scale*u)])
        if k=="unfamiliar":v=u+.11*np.sin(4*scale*u)
        if k=="offset":v+=offset
        if k=="linear":v=u
        return v+rng.normal(0,.015 if k=="noise"else .0001,v.shape)
    p,q,test=observe(a),observe(b),observe(x)
    if k=="shuffle":q=q[rng.permutation(len(q))]
    n=20 if k=="few"else 100
    return (p[:n],q[:n]),test,x

def worker(job):
    pairs,test,_=draw(*job)
    phi,info=calibrate(pairs)
    return dict(learned=phi(test).tolist(),linear=(test@encoding(pairs)).tolist(),rank=info["rank"])

def cases(p):
    for k in GROUPS:
        for i in p["seeds"]:yield k,i
def run(p):
    with ProcessPoolExecutor(5)as pool:
        if not (P/"predictions.json").exists():seal(P/"predictions.json",list(pool.map(worker,cases(p),chunksize=3)))
    seal(D/"lock.json",dict(pin=sha(D/"protocol.json"),outputs=sha(P/"predictions.json")))

def grade(p):
    require(read(D/"lock.json")==dict(pin=sha(D/"protocol.json"),outputs=sha(P/"predictions.json")),"lock")
    ledger=[]
    for job,r in zip(cases(p),read(P/"predictions.json"),strict=True):
        _,_,x=draw(*job)
        ledger.append(dict(group=job[0],rank=r["rank"]==x.shape[1],learned=match(x,r["learned"]),linear=match(x,r["linear"])))
    totals={}
    for k in GROUPS:
        rows=[r for r in ledger if r["group"]==k]
        totals[k]={a:sum(r[a]>.995 for r in rows)for a in ["linear","learned","rank"]}
        print(k,totals[k])
    seal(D/"scores.json",dict(ledger=ledger,totals=totals,lock=sha(D/"lock.json")))
if __name__=="__main__":
    {"run":run,"grade":grade}[sys.argv[1]](protocol())
