"""A new random cohort after architecture changes. All competing policies take the same inputs."""
from .concept_agent import *
from .concept_policy import restore,p,plan
from .concept_worlds import group
import secrets
T=DEST/"confirmation"
P=WEIGHTS/"confirmation"
KINDS=["spatial","circuit","carry","random","router"]
def design():
    f=T/"trial.json"
    files={**sources(),**{k:sha(HOME/"discovery"/k)for k in ["concept_cache.py","cache_fit.py","concept_policy.py","concept_worlds.py","concept_confirm.py","concept_agent.py"]}}
    if not f.exists():
        seal(f,dict(files=files,training=sha(DEST/"fast.json"),kinds=KINDS,
              primary="both conditions satisfied at 32 observations; random control separate; guard requires 0.8 confidence and 0.68 internal cross accuracy",
              seeds={k:[secrets.randbits(48)for _ in range(192)]for k in KINDS}))
    pin=read(f)
    require(pin["files"]==files and pin["training"]==sha(DEST/"fast.json"),"changed")
    return pin

def tasks(kind,seeds):
    if kind!="router":return group(kind,seeds)
    # New domain. A shared pair of selectors chooses which data bits are visible.
    x,_,_=group("random",seeds)
    ys=[];rs=[]
    for xs,seed in zip(x,seeds):
        rng=np.random.default_rng(seed+15)
        a=xs[:,rng.permutation(12)]
        selector=2*(a[:,0]>0)+(a[:,1]>0)
        table=rng.integers(2,12,(4,8))
        y=a[np.arange(len(a))[:,None],table[selector]]*rng.choice([-1,1],size=8)
        ys.append(y)
        r=y[:,rng.permutation(8)]*rng.choice([-1,1],size=8)
        rs.append(np.stack([np.maximum(r[:,0],np.minimum(r[:,1],r[:,2])),r[:,3]*r[:,4]],1))
    return x,np.stack(ys),np.stack(rs)

def choice(p):
    s=p.prod(2)
    return np.column_stack([s.argmax(1),s.max(1)]).tolist()

@torch.inference_mode()
def predict_group(model,x,y,r,q,pool,ask):
    def proposal(a,b,c):
        st=p(model,a,b,q)
        return st,choice(p(model,b,c,2*st-1))
    learned=plan(model,x,y,r,q)
    state=learned.pop("state")
    intent=learned.pop("intent")
    record={k:learned[k]for k in ["raw","direct","calibrated"]}
    for m in ["kernel","linear","net"]:
        st,ratings,_=decide(m,x,y,q,y,r)
        record[m]=choice(ratings)
    for n in [8,16]:
        _,record[str(n)]=proposal(x[:,:n],y[:,:n],r[:,:n])
    paths={}
    for mode in ["active","extra"]:
        a,b,c=x,y,r
        used=np.zeros(pool.shape[:2],dtype=bool)
        k=np.arange(len(pool))[:,None]
        for j in range(4):
            if mode=="active":
                pred=p(model,a,b,pool)
                obj=p(model,b,c,2*pred-1)
                doubt=(pred*(1-pred)).mean(2)+(obj*(1-obj)).mean(2)
                doubt[used]=-1
                take=np.argsort(-doubt,1)[:,:4]
            else:take=np.broadcast_to(np.arange(4*j,4*j+4),(len(pool),4))
            require(not used[k,take].any(),"duplicate")
            used[k,take]=True
            y1,r1=ask(take)
            a,b,c=[np.concatenate([u,v],1)for u,v in [(a,pool[k,take]),(b,y1),(c,r1)]]
        paths[mode]=np.nonzero(used)[1].reshape(len(pool),16).tolist()
        _,record[mode]=proposal(a,b,c)
    return dict(actions=record,state=state.round(5).tolist(),belief=intent.round(5).tolist(),observed=paths,
                evidence=learned["evidence"],mix=learned["alpha"])

def run():
    pin=design()
    model=restore()
    for kind in KINDS:
        x,y,r=tasks(kind,pin["seeds"][kind])
        chunks=[]
        for i in range(0,len(x),16):
            s=slice(i,i+16)
            def ask(ids):
                require(ids.min()>=0 and ids.max()<32,"held out")
                k=np.arange(16)[:,None]
                return y[s][k,32+ids],r[s][k,32+ids]
            chunks.append(predict_group(model,x[s,:32],y[s,:32],r[s,:32],x[s,64:],x[s,32:64],ask))
        seal(P/(kind+".json"),dict(chunks=chunks,trial=sha(T/"trial.json")))
        print(kind,flush=True)

def grade():
    pin=design()
    lock={k:sha(P/(k+".json"))for k in KINDS}
    seal(T/"lock.json",lock)
    out={}
    ledger={}
    for kind in KINDS:
        f=P/(kind+".json")
        d=read(f)
        require(sha(f)==lock[kind]and d["trial"]==sha(T/"trial.json"),"stale")
        x,y,r=tasks(kind,pin["seeds"][kind])
        z=y[:,64:]>0
        target=r[:,64:]>0
        k=np.arange(len(x))
        def join(field):return np.concatenate([np.asarray(row[field])for row in d["chunks"]])
        evidence=join("evidence")
        state=join("state")
        goal=join("belief")
        t=dict(bits=float(((state>=.5)==z).mean()),whole=float(((state>=.5)==z).all(2).mean()),
               ratings=float(((goal>=.5)==target).mean()),feasible=int(target.all(2).any(1).sum()),n=len(k),
               chance=float(target.all(2).mean()),mix=float(join("mix").mean()),arms={})
        for method in d["chunks"][0]["actions"]:
            pair=np.concatenate([np.asarray(row["actions"][method])for row in d["chunks"]])
            pick=pair[:,0].astype(int)
            solved=target[k,pick].all(1)
            accepted=pair[:,1]>=.8
            if method=="calibrated":accepted&=evidence>=.68
            t["arms"][method]=dict(success=int(solved.sum()),preserve=int(target[k,pick,1].sum()),
                 issued=int(accepted.sum()),wrong=int((accepted&~solved).sum()),confidence=float(pair[:,1].mean()))
            ledger[kind+"/"+method]=solved.astype(int).tolist()
        out[kind]=t
        print(kind,{m:v["success"]for m,v in t["arms"].items()},t["arms"]["calibrated"])
    seal(T/"scores.json",dict(stats=out,ledger=ledger,lock=sha(T/"lock.json")))
if __name__=="__main__":
    torch.set_num_threads(2)
    if sys.argv[1]=="run":run()
    grade()
