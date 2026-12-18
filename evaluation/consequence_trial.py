"""Frozen test of feedback sources, with fresh cases and a software behavior check."""
from .relation_trial import tasks,case,unfamiliar,DOMAINS,encode,bits
from discovery.consequence_learn import Consequences,Evidence,D as TRAIN,P as WEIGHTS
from discovery.relation_model import STATES
from forma.paths import *
from concurrent.futures import ProcessPoolExecutor
import numpy as np,secrets,sys,torch

P=WEIGHTS/"trial"
D=TRAIN/"trial"
LIB={v.__name__:v for v in vars(np).values()if isinstance(v,np.ufunc) and "BB->B" in v.types
     and v.nin==2 and v.nout==1 and v.signature is None}
def library(name,seed):
    # External scalar operations. Two anonymous six-bit inputs, unsigned byte output.
    rng=np.random.default_rng(seed)
    x=bits(rng.choice(4096,512,replace=False),12)
    a,b=(x.reshape(-1,2,6)@(1<<np.arange(6))).astype("uint8").T
    with np.errstate(all="ignore"):v=LIB[name](a,b)
    z=bits(v.astype(int),8)
    for _ in range(500):
        # Independent random hyperplanes, no gate library given to solver.
        r=((2*z-1)@rng.normal(size=(8,2))>0).astype(int)
        ok=r.all(1)
        if ok[:32].sum()<2 or min(r[:32].sum(0))<1 or max(r[:32].sum(0))>31:continue
        pos=np.flatnonzero(ok[32:])+32
        neg=np.flatnonzero(~ok[32:])+32
        if not len(pos) or len(neg)<7:continue
        ids=rng.permutation(np.r_[rng.choice(pos),rng.choice(neg,7,replace=False)])
        u=x[:,rng.permutation(12)]*2-1
        w=z[:,rng.permutation(8)]*2-1
        return (u[:32],w[:32],r[:32]*2-1,u[ids]),(w[ids],r[ids])
    return None

def protocol():
    src={f:sha(HOME/f)for f in ["evaluation/consequence_trial.py","evaluation/relation_trial.py",
        "evaluation/shared_world.py","results/relations/consequence/training.json","results/relations/training.json"]}
    path=D/"protocol.json"
    if not path.exists():
        seal(path,dict(files=src,functions=sorted(LIB),numpy=np.__version__,
             confirm=[[k,secrets.randbits(51)]for k in DOMAINS for j in range(256)],
             external=[[k,secrets.randbits(51)]for k in sorted(LIB)for j in range(32)],
             primary="real8 vs original and real0 on fresh confirm, guard failures no higher, every domain at least original. Secondary external and alternate mechanisms. Report invalid cases and separate effects. No checkpoint selection."))
    p=read(path)
    require(p["files"]==src and p["functions"]==sorted(LIB) and p["numpy"]==np.__version__,"changed")
    tr=read(TRAIN/"training.json")
    for n,h in tr["files"].items():require(h==sha(HOME/"discovery"/(n+".py")),"training source")
    return p

def jobs(stage):
    if stage in ("v1","new"):return tasks(stage)
    return protocol()[stage]
def sample(stage,j):
    return dict(v1=case,new=unfamiliar,confirm=case,external=library)[stage](*j)

def load_models():
    nets={}
    for name,log in read(TRAIN/"training.json")["logs"].items():
        for r in log:
            if name!="real"and r["epoch"]!=8:continue
            k=str(r["epoch"])
            path=WEIGHTS/f"{name}-{k}.pt"
            require(sha(path)==r["sha"],"changed")
            net=Consequences()
            net.load_state_dict(torch.load(path,weights_only=True,map_location="cpu"))
            nets[name+k]=net.eval()
    return nets
def init():
    global agent,nets
    torch.set_num_threads(1)
    agent=Evidence()
    nets=load_models()
@torch.no_grad()
def worker(job):
    stage,chunk=job
    inputs=[]
    for j in chunk:
        row=sample(stage,j)
        inputs.append(None if row is None else row[0])
    rows=[r for r in inputs if r is not None]
    if not rows:return [None]*len(inputs)
    data=list(map(np.stack,zip(*rows)))
    f=agent.build(data)
    scores={}
    for name,model in nets.items():
        score,density,_=model(*f)
        scores[name]=(score.argmax(1).numpy(),STATES[density.argmax(2).numpy()])
    scores["original"]=(f[6][:,:,2].argmax(1).numpy(),np.where(f[1].numpy()>0,1,-1))
    out=iter([{k:encode(a[i],v[i])for k,(a,v)in scores.items()} for i in range(len(rows))])
    return [next(out)if r is not None else None for r in inputs]

STAGES=["v1","new","confirm","external"]
def run():
    protocol()
    with ProcessPoolExecutor(5,initializer=init)as pool:
        for stage in STAGES:
            cases=jobs(stage)
            if not (P/(stage+".json")).exists():
                chunks=[(stage,cases[i:i+16])for i in range(0,len(cases),16)]
                seal(P/(stage+".json"),sum(pool.map(worker,chunks),[]))
            seal(D/(stage+"-lock.json"),dict(pin=sha(D/"protocol.json"),outputs=sha(P/(stage+".json"))))
            print("locked",stage,flush=True)

def grade(stage):
    f=P/(stage+".json")
    require(read(D/(stage+"-lock.json"))==dict(pin=sha(D/"protocol.json"),outputs=sha(f)),"lock")
    ledger=[]
    excluded=[]
    for j,row in zip(jobs(stage),read(f),strict=True):
        value=sample(stage,j)
        if value is None:
            require(row is None,"exclusion")
            excluded.append(j)
            continue
        (x,z,r,q),(target,w)=value
        require(w.all(1).sum()==1 and (x[:,None]!=q).any(2).all(),"invalid")
        rec={}
        for arm,(idx,codes)in row.items():
            success=int(w[idx].all())
            exact=np.array(codes)==encode(0,target)[1]
            rec[arm]=dict(success=success,guard_failure=int(not w[idx,1]),both=success*int(exact[idx]),effects=int(exact.sum()))
        ledger.append(dict(domain=j[0],scores=rec))
    totals={}
    for domain in [*sorted(set(r["domain"]for r in ledger)),"all"]:
        rows=[r["scores"]for r in ledger if domain=="all"or r["domain"]==domain]
        totals[domain]={a:dict(n=len(rows),**{k:sum(r[a][k]for r in rows)for k in rows[0][a]})for a in rows[0]}
        if domain=="all"or stage!="external":print(stage,domain,{k:v["success"]for k,v in totals[domain].items()})
    if stage in ("v1","new"):
        old=read(HOME/"results/relations/evaluation"/(stage+".json"))["totals"]
        require(totals["all"]["original"]==old["all"]["base"],"baseline mismatch")
    paired={}
    for a in ["original","effect8","imitate8","real0"]:
        delta=np.array([r["scores"]["real8"]["success"]-r["scores"][a]["success"]for r in ledger])
        rng=np.random.default_rng(6235)
        samples=rng.choice(delta,(5000,len(delta))).mean(1)
        paired[a]=dict(delta=float(delta.mean()),ci=np.quantile(samples,[.025,.975]).tolist())
    print(stage,len(excluded),paired,totals["all"]["real8"])
    seal(D/(stage+".json"),dict(totals=totals,ledger=ledger,paired=paired,excluded=excluded,lock=sha(D/(stage+"-lock.json"))))
if __name__=="__main__":
    if sys.argv[1]=="run":run()
    for s in STAGES:grade(s)
