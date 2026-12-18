"""Goal-only experiments. No optimal path is supplied. Every probe must be reachable."""
from discovery.path_value import *
from discovery.navigator import memory,search
import sys
from discovery.frontier import explore
R=D/"transfer"
F=P/"transfer"
ARMS=["fifo","guided","frozen","memory","base","initial","round1","agent"]
BUDGET=192

def design():
    hashes=[sha(p)for p in [__file__,HOME/"discovery/frontier.py",*[D/"frontier"/f"{i}.json" for i in range(1,5)],HOME/"discovery/navigator.py",HOME/"discovery/path_value.py",
            HOME/"discovery/process_core.py",D/"training.json",D/"path-training.json"]]
    if not (R/"spec.json").exists():
        seal(R/"spec.json",dict(files=hashes,arms=ARMS,budget=BUDGET,
             jobs=[[kind,secrets.randbits(51)]for kind in ["local","hidden","fork","mixed"]for i in range(24)],
             primary="round 4 vs round 1, initial, previous agent and other arms. Paired by world. All goals count, failures cost full budget."))
    spec=read(R/"spec.json")
    require(spec["files"]==hashes,"changed protocol")
    return spec

def cases(kind,seed):
    rng=np.random.default_rng(seed)
    commands=rng.choice(16,4,replace=False)
    label=rng.permutation(256)if kind in ("hidden","fork")else np.arange(256)
    x=np.arange(256)
    if kind=="mixed":
        table=rng.integers(256,size=(256,4))
    else:
        fwd=x+1
        back=x-1
        side=x-rng.integers(2,12,size=256)if kind=="fork"else x
        jump=x+2 if kind=="local"else x-rng.integers(0,4,size=256)
        base=np.clip(np.stack([fwd,back,side,jump],1),0,255)
        tbl=np.stack([row[rng.permutation(4)]for row in base])
        table=np.empty_like(tbl)
        table[label]=label[tbl]
    obs=rng.choice(1024,32,replace=False)
    targets=rng.permutation(np.array([12,36,72,108,148]))
    for j in range(10):
        if j==5:
            for i in rng.choice(256,64,replace=False):table[i]=table[i,rng.permutation(4)]
        examples=[[int(i//4),int(i%4),int(table[i//4,i%4])]for i in obs]
        start=int(label[rng.integers(0,6)])
        if kind=="mixed":start=int(rng.integers(256))
        d={start:0}
        todo=[start]
        for s in todo:
            for t in table[s]:
                if int(t)not in d:
                    d[int(t)]=d[s]+1
                    todo.append(int(t))
        goal=int(rng.choice(todo[-32:])) if kind=="mixed"else int(label[targets[j%5]+rng.integers(0,7)])
        yield commands,examples,start,goal,table,d[goal]

def execute(spec,half):
    weights=dict(initial=[1.,0.,0.,0.,0.,0.,0.,0.],round1=read(D/"frontier/1.json")["weights"],agent=read(D/"frontier/4.json")["weights"])
    net=restore()
    value=load_policy()
    if half:
        require(read(R/"lock0.json")==dict(spec=key(spec),journals=[sha(F/f"{i}-0.json")for i in range(len(spec["jobs"]))]),"restart")
    hashes=[]
    for i,job in enumerate(spec["jobs"]):
        books=read(F/f"{i}-0.json")["books"] if half else {a:memory()for a in ARMS}
        records=[]
        for j,(commands,examples,start,goal,table,_)in enumerate(cases(*job)):
            if j//5!=half:continue
            if j%5==0:mu=compile_model(net,commands,examples)
            v=value.priorities(mu,goal)
            outcomes={}
            for arm in ARMS:
                def ask(s,a):return table[s,a]
                if arm in weights:
                    res,after=explore(start,goal,4,examples,books[arm],ask,BUDGET,v,weights[arm])
                else:res,after=search(start,goal,4,examples,books[arm],ask,BUDGET,
                    v if arm not in ("fifo","memory")else None,arm!="flat")
                outcomes[arm]=res
                if arm in ("agent","base","initial","round1","memory")or (arm=="frozen"and j==0):books[arm]=after
            records.append(outcomes)
        f=F/f"{i}-{half}.json"
        seal(f,dict(records=records,books=books))
        hashes.append(sha(f))
    seal(R/f"lock{half}.json",dict(spec=key(spec),journals=hashes))
    print("sealed",half,len(hashes))

def grade(spec):
    for h in range(2):
        require(read(R/f"lock{h}.json")==dict(spec=key(spec),journals=[sha(F/f"{i}-{h}.json")for i in range(len(spec["jobs"]))]),"seal")
    rows=[]
    for i,job in enumerate(spec["jobs"]):
        results=sum([read(F/f"{i}-{h}.json")["records"]for h in range(2)],[])
        for j,((_,obs,start,goal,table,opt),out)in enumerate(zip(cases(*job),results,strict=True)):
            row=dict(world=i,family=job[0],episode=j,opt=opt)
            for a in ARMS:
                o=out[a]
                seen={(s,b):t for s,b,t in obs}
                reach={start}
                require(len(o["calls"])<=BUDGET,"over budget")
                for s,b,t in o["calls"]:
                    for _ in range(len(obs)):
                        size=len(reach)
                        reach.update(u for v,w,u in obs if v in reach)
                        if len(reach)==size:break
                    require(s in reach and 0<=b<4 and (s,b)not in seen and table[s,b]==t,"probe")
                    reach.add(t)
                    seen[s,b]=t
                ok=o["path"]is not None
                if ok:
                    pos=start
                    for s,b,t in o["path"]:
                        require(s==pos and seen[s,b]==t and table[s,b]==t,"execution")
                        pos=t
                    require(pos==goal and len(o["path"])>=opt,"wrong goal")
                row[a]=dict(ok=int(ok),cost=len(o["calls"])if ok else BUDGET,length=len(o["path"]or []),
                    conflict=int(o["mismatch"]>0),recovered=int(o["mismatch"]>0 and ok),chunks=o["segments"])
            rows.append(row)
    totals={}
    for name,pred in dict(all=lambda r:True,early=lambda r:r["episode"]<5,late=lambda r:r["episode"]>=5,
        shift=lambda r:r["episode"]==5,short=lambda r:r["opt"]<16,medium=lambda r:16<=r["opt"]<64,
        long=lambda r:r["opt"]>=64,extreme=lambda r:r["opt"]>=100,
        **{k:lambda r,k=k:r["family"]==k for k in set(r["family"]for r in rows)}).items():
        rr=[r for r in rows if pred(r)]
        total={a:{m:sum(r[a][m]for r in rr)for m in rows[0][a]}for a in ARMS}
        totals[name]=dict(n=len(rr),**total)
        print(name,len(rr),[total[a]["ok"]for a in ARMS])
    rng=np.random.default_rng(128)
    ci={}
    for a in ARMS[:-1]:
        diff=np.array([r["agent"]["ok"]-r[a]["ok"]for r in rows]).reshape(-1,10).mean(1)
        ci[a]=np.quantile(rng.choice(diff,(10000,len(diff))).mean(1),[.025,.975]).tolist()
    seal(R/"scores.json",dict(totals=totals,intervals=ci,rows=rows))
if __name__=="__main__":
    torch.set_num_threads(1)
    spec=design()
    if sys.argv[1]=="grade":grade(spec)
    else:execute(spec,int(sys.argv[1]))
