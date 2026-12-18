"""Independent check of conditional guarantees. No true arity revealed to the planner."""
from .possible_worlds import scene,judge,A,S,X
from .possible import propose
from .certify import certify
from .concept_joint import load_joint
from forma.paths import *
import numpy as np,sys,secrets,torch
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
P=STATE/"possible"/"proof"
D=HOME/"results/possible/proof"
KINDS=["local","sparse","original","coupled","noise"]
def design():
    hashes={k:sha(HOME/"discovery"/(k+".py"))for k in ["possible","possible_worlds","proof_trial","certify"]}
    f=D/"protocol.json"
    if not f.exists():seal(f,dict(files=hashes,seeds={k:[secrets.randbits(46)for _ in range(96)]for k in KINDS},
        criterion="4 single-action checks, then conditional proof of endpoint for every consistent rule. Only local/sparse guaranteed arity <=3.",
        model=sha(STATE/"neural_core/joint-2200.pt")))
    p=read(f)
    require(p["files"]==hashes and p["model"]==sha(STATE/"neural_core/joint-2200.pt"),"changed")
    return p
def cases():
    pin=design()
    for k in KINDS:
        for i in pin["seeds"][k]:yield k,i

def instance(kind,seed):
    if kind not in ("local","sparse"):return scene(kind,seed)
    rng=np.random.default_rng(seed)
    def draw(d,n,k):
        cols=np.stack([rng.choice(d,k,replace=False)for _ in range(n)])
        values=rng.choice([-1,1],(n,2**k))
        def evaluate(v):
            code=(v[:,cols]>0).astype(int)@(1<<np.arange(k))
            return values[np.arange(n),code]
        return evaluate
    step=draw(12,8,2 if kind=="sparse"else 3)
    rate=draw(8,2,2 if kind=="sparse"else 3)
    start=S[rng.integers(256)]
    ix=rng.choice(np.flatnonzero((X[:,:8]!=start).any(1)),24,replace=False)
    x=X[ix]
    y=step(x)
    return (x,y,rate(y),start),step,rate

def init():
    global M
    torch.set_num_threads(1)
    M=load_joint()
def trial(pair):
    (x,y,r,start),step,rate=instance(*pair)
    scores,_=propose(M,x,y,r,start,A,pair[1]^203)
    selected=np.argsort(-scores["hybrid"].reshape(16,16).max(1))[:4]
    first=np.column_stack([np.tile(start,(4,1)),A[selected]])
    mid=step(first)
    flags=rate(mid)
    a,b,c=[np.vstack([v,u])for v,u in [(x,first),(y,mid),(r,flags)]]
    records={}
    for bound in (3,5,12):
        valid,reason=certify(a,b,c,A,mid,flags,bound)
        plans=[int(selected[i]*16+j)for i,j in valid]
        records[str(bound)]=dict(plans=plans,reason=reason)
    return dict(records=records,first=selected.tolist())
def grade():
    pin=design()
    f=P/"recommendations.json"
    seal(D/"lock.json",dict(pin=sha(D/"protocol.json"),outputs=sha(f)))
    totals={}
    ledger=[]
    for pair,row in zip(cases(),read(f),strict=True):
        safe,ok=judge(instance(*pair))
        consider=ok.reshape(16,16)[row["first"]]
        for k,r in row["records"].items():
            chosen=r["plans"]
            bad=sum(not ok[i]for i in chosen)
            cert=bool(chosen)
            c=totals.setdefault(pair[0]+"/"+k,Counter())
            c.update(n=1,feasible=int(ok.any()),available=int(consider.any()),certified=int(cert),plans=len(chosen),
              incorrect_plans=int(bad),wrong_cases=int(bad>0),refuted=int("refuted"in r["reason"]))
            ledger.append(dict(group=pair[0],bound=k,certified=cert,wrong=int(bad)))
    seal(D/"scores.json",dict(totals=totals,ledger=ledger,lock=sha(D/"lock.json")))
    for k,t in totals.items():print(k,t["available"],t["certified"],t["wrong_cases"],t["plans"],t["incorrect_plans"])
if __name__=="__main__":
    design()
    if sys.argv[1]=="run":
        with ProcessPoolExecutor(5,initializer=init)as pool:seal(P/"recommendations.json",list(pool.map(trial,cases(),chunksize=6)))
    grade()
