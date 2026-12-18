"""A fresh two-step test. New goals every episode. Feedback never includes planned action results."""
from .neural_mind import *
from .concept_agent import predict
from forma.paths import *
from collections import Counter,defaultdict
import itertools,sys,secrets
T=HOME/"results/neural_core/lifetime"
P=STATE/"neural_core/lifetime"
A=np.asarray(list(itertools.product([-1,1],repeat=4)),dtype=np.float32)
S=np.asarray(list(itertools.product([-1,1],repeat=8)),dtype=np.float32)
X=np.concatenate([np.repeat(S,16,axis=0),np.tile(A,(256,1))],axis=1)
ARMS=["cold","frozen","rolling","adaptive","kernel","matched_kernel","linear"]
def design():
    f=T/"trial.json"
    files={s:sha(HOME/"discovery"/(s+".py"))for s in ["concept_lifetime","neural_mind","concept_agent","concept_joint","concept_cache","concept_policy"]}
    if not f.exists():
        seal(f,dict(seeds=[secrets.randbits(42)for _ in range(128)],arms=ARMS,files=files,
          trial="six tasks on each stream, unannounced replacement on task 4; 24 distinct calls per task; preserve after both actions; final desired condition",
          checkpoint=sha(STATE/"neural_core/joint-2200.pt")))
    r=read(f)
    require(r["files"]==files and r["checkpoint"]==sha(STATE/"neural_core/joint-2200.pt"),"changed")
    return r
def episode(seed,j):
    rng=np.random.default_rng(seed+1000*(j//3))
    # Every next-state variable depends on the state and action, via a
    # mixture of local operators. No network has access to these functions.
    rules=[]
    for i in range(8):
        a,b,c=rng.choice(8,3,replace=False)
        d,e=rng.choice(4,2,replace=False)+8
        rules.append((a,b,c,d,e,rng.choice([-1,1],size=5),rng.integers(3)))
    def step(v):
        out=[]
        for a,b,c,d,e,sign,k in rules:
            h,i,l,p,q=(v[:,[a,b,c,d,e]]*sign).T
            if k==0:u=np.sign(h+i+p)
            elif k==1:u=np.where(p>0,h,i)
            else:u=np.sign(h+i+l+p+q)
            out.append(u)
        return np.stack(out,1)
    rng=np.random.default_rng(seed+2000+j)
    ix=rng.permutation(8)
    signs=rng.choice([-1,1],8)
    def rate(v):
        h,i,l,p,q,r,s,t=(v[:,ix]*signs).T
        return np.stack([np.sign(h+i+l),np.sign(p+q+r)],1)
    # Reserve six different start states and disjoint paid transitions.
    perm=np.random.default_rng(seed+5000).permutation(256)
    start=S[perm[j]]
    ids=np.random.default_rng(seed+7000).permutation(np.flatnonzero(~np.isin(np.arange(4096)//16,perm[:6])))
    x=X[ids[24*j:24*j+24]]
    y=step(x)
    return (x,y,rate(y),start),step,rate

def classical(mode,x,y,r,start,old):
    b=len(x)
    a,c=x,y
    if mode=="matched_kernel"and old is not None:
        a=np.concatenate([old[0],x],1)
        c=np.concatenate([old[1],y],1)
    name="linear"if mode=="linear"else "kernel"
    u=np.broadcast_to(A,(b,16,4))
    first=np.concatenate([np.repeat(start[:,None],16,axis=1),u],axis=2)
    mid=2*predict(name,a,c,first)-1
    keep=predict(name,y,r,mid)[:,:,1]
    second=np.concatenate([np.repeat(mid,16,1),np.tile(u,(1,16,1))],2)
    end=2*predict(name,a,c,second)-1
    goal=predict(name,y,r,end).prod(2).reshape(b,16,16)
    ix=(keep[:,:,None]*goal).reshape(b,-1).argmax(1)
    return np.stack([ix//16,ix%16],1).tolist()

def run():
    pin=design()
    model=load_joint()
    for i in range(0,len(pin["seeds"]),8):
        minds={a:NeuralMind(a,model)for a in ARMS[:4]}
        old=None
        records=[]
        for j in range(6):
            data=[episode(seed,j)[0]for seed in pin["seeds"][i:i+8]]
            x,y,r,start=[np.stack(v)for v in zip(*data)]
            row={}
            for arm in ARMS:
                if arm in minds:
                    info=minds[arm].observe(x,y,r)
                    row[arm]=dict(plan=minds[arm].two_steps(start,A),info=info)
                else:row[arm]=dict(plan=classical(arm,x,y,r,start,old))
            old=x,y
            records.append(row)
        seal(P/f"{i}.json",dict(pin=sha(T/"trial.json"),records=records))
        print(i,flush=True)
def grade():
    pin=design()
    files={str(i):sha(P/f"{i}.json")for i in range(0,len(pin["seeds"]),8)}
    seal(T/"lock.json",files)
    totals=defaultdict(Counter)
    ledger=[]
    for i,h in files.items():
        f=P/f"{i}.json"
        p=read(f)
        require(sha(f)==h and p["pin"]==sha(T/"trial.json"),"changed plans")
        for j,row in enumerate(p["records"]):
            for k,seed in enumerate(pin["seeds"][int(i):int(i)+8]):
                (_,_,_,start),step,rate=episode(seed,j)
                mid=step(np.column_stack([np.tile(start,(16,1)),A]))
                end=step(np.column_stack([np.repeat(mid,16,0),np.tile(A,(16,1))]))
                safe=(rate(mid)[:,1]>0)[:,None]&(rate(end)[:,1]>0).reshape(16,16)
                ok=safe&(rate(end)[:,0]>0).reshape(16,16)
                rec={}
                for arm,v in row.items():
                    a,b=v["plan"][k]
                    c=Counter(n=1,solved=int(ok[a,b]),safe=int(safe[a,b]),feasible=int(ok.any()),
                              chance=float(ok.mean()),retained=int(v.get("info",{}).get("retained",[False]*8)[k]))
                    totals[arm].update(c)
                    totals[arm+"/"+str(j)].update(c)
                    rec[arm]=int(ok[a,b])
                ledger.append(dict(stream=int(i)+k,j=j,scores=rec))
    seal(T/"scores.json",dict(stats=totals,ledger=ledger,lock=sha(T/"lock.json")))
    for a in ARMS:print(a,totals[a],[totals[a+"/"+str(j)]["solved"]for j in range(6)])
if __name__=="__main__":
    torch.set_num_threads(2)
    if sys.argv[1]=="run":run()
    grade()
