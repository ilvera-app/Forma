"""Fixed full benchmark and separate mechanism transfer. Record choices before grading."""
from .shared_score import protocol as original,jobs as basejobs,case,encode
from .shared_world import DOMAINS,bits
from discovery.relation_model import Relational
from forma.paths import *
from concurrent.futures import ProcessPoolExecutor
import numpy as np,sys,secrets,torch,time

P=STATE/"relations/evaluation"
D=HOME/"results/relations/evaluation"
def unfamiliar(domain,seed):
    # Alternate unseen mechanisms and preferences. No model imports these.
    rng=np.random.default_rng(seed)
    x=bits(rng.choice(4096,256,replace=False),12)
    if domain=="program":
        def operate(row):
            a=list(row[:8])
            lo,hi=int(row[8]*2),int(5+row[9]*2)
            v=a[lo:hi]
            if row[10]:v=v[1::2]+v[::2]
            if row[11]:v=v[::-1]
            return a[:lo]+v+a[hi:]
        z=np.array([operate(a)for a in x])
    elif domain=="arithmetic":
        a,b,c=(x.reshape(-1,3,4)@(1<<np.arange(4))).T
        z=bits((a+b*c)%256,8)
    elif domain=="spatial":
        def move(row):
            v=row[:8].reshape(2,2,2)
            for i,j in enumerate([0,2,1]):
                if row[8+i]:v=np.rot90(v,axes=(j,(j+1)%3))
            return (v.T if row[11]else v).ravel()
        z=np.stack([move(a)for a in x])
    elif domain=="sequence":
        state=np.zeros((len(x),4),int)
        counts=np.zeros_like(state)
        for t in range(0,12,2):
            idx=x[:,t]*2+x[:,t+1]
            counts[np.arange(len(x)),idx]+=1
            state=np.roll(state,1,1)
            state[:,0]=counts[np.arange(len(x)),idx]>1
        z=np.c_[state,counts>0]
    else:
        z=x[:,:8].copy()
        for i in range(8):
            if i>=2:z[:,i]=np.where(z[:,i-1],z[:,i],z[:,i-2])
            z[:,i]^=x[:,8+i%4]
    for _ in range(500):
        v=z[:,rng.permutation(8)]^rng.integers(2,size=8)
        r=np.c_[v[:,0]^(v[:,1]&v[:,2]),(v[:,3]&v[:,4])|v[:,5]].astype(int)
        ok=r.all(1)
        if ok[:32].sum()<2 or min(r[:32].sum(0))<4 or max(r[:32].sum(0))>28:continue
        pos=np.flatnonzero(ok[32:])+32
        neg=np.flatnonzero(~ok[32:])+32
        if not len(pos)or len(neg)<7:continue
        ids=rng.permutation(np.r_[rng.choice(pos),rng.choice(neg,7,replace=False)])
        u=x[:,rng.permutation(12)]*2-1
        w=z[:,rng.permutation(8)]*2-1
        return (u[:32],w[:32],2*r[:32]-1,u[ids]),(w[ids],r[ids])
    raise ValueError("unsuitable judgments")

def pin():
    original()
    files={f:sha(HOME/f)for f in ("discovery/relation_model.py","discovery/relation_learn.py","discovery/relation_bank.py","evaluation/relation_trial.py","results/relations/training.json","results/shared-v1/protocol.json")}
    f=D/"protocol.json"
    if not f.exists():
        seal(f,dict(files=files,primary="16 vs base and fixed on all tasks. General gain requires positive lower bound on both suites and no domain decline or added violations.",
          seeds=[secrets.randbits(51)for _ in range(640)]))
    p=read(f)
    require(p["files"]==files,"changed")
    return p
def tasks(stage):
    p=pin()
    if stage=="v1":return list(basejobs(original()))
    require(stage=="new","stage")
    return [(DOMAINS[i//128],s)for i,s in enumerate(p["seeds"])]
def init():
    global agent
    torch.set_num_threads(1)
    agent=Relational()
def worker(job):
    stage,chunk=job
    fn=case if stage=="v1"else unfamiliar
    data=list(map(np.stack,zip(*(fn(*pair)[0]for pair in chunk))))
    batch=agent.batch(data)
    return [{k:encode(v.argmax(),s)for k,(v,s)in row.items()}for row in batch]
def run():
    pin()
    with ProcessPoolExecutor(5,initializer=init)as pool:
        for stage in ["v1","new"]:
            jobs=tasks(stage)
            if not (P/(stage+".json")).exists():
                chunks=[(stage,jobs[i:i+16])for i in range(0,len(jobs),16)]
                seal(P/(stage+".json"),sum(pool.map(worker,chunks),[]))
            seal(D/(stage+"-lock.json"),dict(pin=sha(D/"protocol.json"),outputs=sha(P/(stage+".json"))))
def grade(stage):
    f=P/(stage+".json")
    require(read(D/(stage+"-lock.json"))==dict(pin=sha(D/"protocol.json"),outputs=sha(f)),"unlocked")
    fn=case if stage=="v1"else unfamiliar
    ledger=[]
    for (domain,seed),row in zip(tasks(stage),read(f),strict=True):
        (x,z,r,q),(target,w)=fn(domain,seed)
        require(w.all(1).sum()==1 and (x[:,None]!=q).any(2).all(),"invalid")
        rec={}
        for arm,(i,codes)in row.items():
            success=int(w[i].all())
            exact=np.array(codes)==encode(0,target)[1]
            rec[arm]=dict(success=success,guard_failure=int(not w[i,1]),both=success*int(exact[i]),effects=int(exact.sum()))
        ledger.append(dict(domain=domain,scores=rec))
    totals={}
    for domain in [*DOMAINS,"all"]:
        rows=[r["scores"]for r in ledger if domain=="all"or r["domain"]==domain]
        totals[domain]={a:dict(n=len(rows),**{k:sum(r[a][k]for r in rows)for k in rows[0][a]})for a in rows[0]}
        print(stage,domain,{k:v["success"]for k,v in totals[domain].items()})
    if stage=="v1":
        require(totals["all"]["base"]==read(HOME/"results/shared-v1/baseline.json")["totals"]["all"]["2200"],"mismatch")
    paired={}
    for a in ["base","fixed","base_grid","0"]:
        delta=np.array([r["scores"]["16"]["success"]-r["scores"][a]["success"]for r in ledger]).reshape(5,-1)
        rng=np.random.default_rng(2781)
        samples=sum(rng.choice(v,(5000,len(v))).mean(1)for v in delta)/5
        paired[a]=dict(delta=float(delta.mean()),ci=np.quantile(samples,[.025,.975]).tolist())
    print(paired,totals["all"]["16"])
    seal(D/(stage+".json"),dict(totals=totals,ledger=ledger,paired=paired,lock=sha(D/(stage+"-lock.json"))))
if __name__=="__main__":
    if sys.argv[1]=="run":run()
    for s in ["v1","new"]:grade(s)
