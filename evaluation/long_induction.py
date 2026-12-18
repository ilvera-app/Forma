"""Compile predictions on a public input grid before executing any hidden rollout."""
from .recurrent_time import system,bits
from discovery.inductive_runtime import Mind,STATES,torch,np
from discovery.diverse_training import D as ROOT,P as STATE0
from discovery.experience_mind import ExperienceMind,fit
from discovery.relation_model import feasible
from forma.paths import *
from concurrent.futures import ProcessPoolExecutor
import secrets,sys
D=ROOT/"horizon"
P=STATE0/"horizon"
KINDS=["deque","bytes","set","register","propagation","pipeline"]
HORIZONS=[1,2,4,8,16,32,64,128]
def design():
    hashes={f:sha(HOME/f)for f in ["evaluation/long_induction.py","evaluation/recurrent_time.py",
        "discovery/inductive_model.py","discovery/inductive_runtime.py","discovery/experience_mind.py",
        "results/induction-v1/protocol.json"]}
    path=D/"design.json"
    if not path.exists():
        seal(path,dict(files=hashes,jobs=[[k,secrets.randbits(51)]for k in KINDS for j in range(8)],
             criterion="32 one-step demonstrations. Freeze all transition predictions first. 64 trajectories per world. Exact endpoint and entire path at powers of two to 128. Privileged feedback diagnostics at intervals 1,4,16 excluded from main."))
    p=read(path)
    require(p["files"]==hashes,"changed")
    return p

def machine(k,rng):
    if k in KINDS[:4]:return system(k,rng)
    perm=rng.permutation(8)
    def step(v):
        x=v[:,perm].copy()
        a,b,c,d=v[:,8:].T
        if k=="propagation":
            left=np.roll(x,-1,1)
            right=np.roll(x,1,1)
            nxt=np.where(a[:,None]>0,np.maximum(left,right),x*right)
            nxt[:,0]=np.where(b>0,c,d)
        else:
            nxt=np.roll(x,1,1)
            nxt[:,0]=np.where(a>0,x[:,3],b)
            nxt[:,4]=np.where(c>0,x[:,7]*x[:,2],d)
        return nxt[:,np.argsort(perm)]
    return step

def scenario(k,s):
    rng=np.random.default_rng(s)
    step=machine(k,rng)
    obs=bits(rng.choice(4096,32,replace=False),12)*2-1
    z=step(obs)
    commands=bits(rng.choice(16,8,replace=False),4)*2-1
    states=bits(np.arange(256),8)*2-1
    grid=np.c_[np.repeat(states,8,0),np.tile(commands,(256,1))]
    return obs,z,grid,step

def setup():
    global agent,history
    torch.set_num_threads(1)
    agent=Mind(True)
    history=ExperienceMind()

def work(job):
    x,z,grid,_=scenario(*job)
    # Neutral rewards. Only the effect prediction heads are evaluated.
    r=np.ones((32,2))
    names=["decision","narrow","initial","state","early_memory","previous"]
    values={k:[]for k in names}
    book=fit(x,z)
    for q in np.split(grid,16):
        data=agent.builder.build(x[None],z[None],r[None],q[None])
        with torch.no_grad():
            for tag in names[:4]:
                _,density,_=agent.heads[tag](*data)
                values[tag].extend(density[0].argmax(1).tolist())
        arms,_=history.effects(x[None],z[None],q[None],[book])
        valid=feasible(x,z,q)
        for tag,arm in [("early_memory","adaptive"),("previous","frozen")]:
            score=.5*arms[arm][0]@STATES.T+np.where(valid,0.,-50.)
            values[tag].extend(score.argmax(1).tolist())
    # Convert lexicographic state IDs back into low-bit-first table rows.
    ids=(STATES>0)@(1<<np.arange(8))
    return {k:ids[np.array(a)].tolist()for k,a in values.items()}
def run(p):
    seal(D/"pin.json",dict(train=sha(ROOT/"training.json"),design=sha(D/"design.json")))
    with ProcessPoolExecutor(3,initializer=setup)as pool:
        if not (P/"predictions.json").exists():seal(P/"predictions.json",list(pool.map(work,p["jobs"])))
    seal(D/"lock.json",dict(pin=sha(D/"pin.json"),outputs=sha(P/"predictions.json")))

def grade(p):
    require(read(D/"lock.json")==dict(pin=sha(D/"pin.json"),outputs=sha(P/"predictions.json")),"lock")
    ledger=[]
    for job,record in zip(p["jobs"],read(P/"predictions.json"),strict=True):
        obs,z,grid,step=scenario(*job)
        actual=(step(grid)>0)@(1<<np.arange(8))
        rng=np.random.default_rng(job[1]^7528)
        ids=rng.choice(np.flatnonzero(~(grid[:,None,:]==obs[None,:,:]).all(-1).any(1)),64,replace=False)
        start=ids//8
        actions=rng.integers(8,size=(128,len(ids)))
        actions[0]=ids%8
        tables={name:np.asarray(t)for name,t in record.items()}
        tables["persistence"]=np.arange(2048)//8
        for period in (1,4,16):tables[f"refresh{period}"]=tables["decision"]
        states={name:start.copy()for name in tables}
        alive={name:np.ones(len(ids),bool)for name in tables}
        truth=start.copy()
        for i,event in enumerate(actions):
            future=actual[truth*8+event]
            for name,table in tables.items():
                if name.startswith("refresh")and i%int(name[7:])==0:states[name]=truth
                states[name]=table[states[name]*8+event]
                alive[name]&=states[name]==future
            truth=future
            if i+1 in HORIZONS:
                ledger.append(dict(family=job[0],horizon=i+1,
                    endpoint={k:int(sum(v==truth))for k,v in states.items()},
                    path={k:int(sum(v))for k,v in alive.items()}))
    totals={}
    for k in KINDS+["all"]:
        for h in HORIZONS:
            rows=[r for r in ledger if k in ("all",r["family"])and r["horizon"]==h]
            stats={metric:{name:sum(r[metric][name] for r in rows)for name in rows[0][metric]}for metric in ["endpoint","path"]}
            totals[f"{k}/{h}"]=dict(n=len(rows)*64,**stats)
            if k=="all":print(h,stats["endpoint"],stats["path"]["decision"])
    seal(D/"scores.json",dict(ledger=ledger,totals=totals,lock=sha(D/"lock.json")))
if __name__=="__main__":
    p=design()
    if sys.argv[1]=="run":run(p)
    if sys.argv[1]!="design":grade(p)
