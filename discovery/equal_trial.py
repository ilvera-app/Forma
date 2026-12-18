"""Equal query budgets and independent model seeds. Score after freezing all answers."""
import time
from .possible_trial import *
from .possible import compile_views,simulate,alternatives,Program,codes
from .verify_plans import final_stage
D=DEST/"equal"
P=BANK/"equal"
ARMS=["hybrid","symbolic","neural","neighbor"]
def protocol():
    f=D/"protocol.json"
    h={n:sha(HOME/"discovery"/(n+".py")) for n in ["possible","possible_worlds","equal_trial","verify_plans"]}
    if not f.exists():
        seal(f,dict(files=h,checkpoint=pin()["base"],cases=[
            [k,secrets.randbits(51),secrets.randbits(51)] for k in TRAIN+EXTRA for i in range(128)],
            arms=ARMS,criterion="hybrid vs symbolic on pooled unfamiliar. Four independent reset probes each. Count all cases."))
    p=read(f)
    require(p["files"]==h and p["checkpoint"]==pin()["base"],"changed")
    return p

def nearest(x,y,r,u):
    mid=y[np.argmax(u@x.T,1)]
    return (r[np.argmax(mid@y.T,1)]>0).astype(float),mid

def neutral(x,y,r):
    return [np.zeros((b.shape[1],a.shape[1]))for a,b in [(x,y),(y,r)]]

@torch.inference_mode()
def select(model,data,observe,arm,seed):
    x,y,r,start=data
    st=np.c_[np.tile(start,(16,1)),A]
    rng=np.random.default_rng(seed)
    if arm=="neighbor":
        rating,mid=nearest(x,y,r,st)
        fin,_=nearest(x,y,r,np.c_[np.repeat(mid,16,0),np.tile(A,(16,1))])
        score=np.repeat(rating[:,1],16)*fin.prod(1)
    elif arm=="symbolic":
        score=simulate(x,y,r,A,st,neutral(x,y,r),seed,prior=False)["vote"]
    else:
        _,score,cx,cr=compile_views(model,x,y,r,start,A)
        if arm=="hybrid":
            score=.35*score+.65*simulate(x,y,r,A,st,(cx,cr),seed)["vote"]
    picks=np.argsort(-score.reshape(16,16).max(1),kind="stable")[:4]
    mid,flags=observe(picks)
    kept=np.where(flags[:,1]>0)[0]
    if not len(kept):return None
    u=np.c_[np.repeat(mid[kept],16,0),np.tile(A,(len(kept),1))]
    a,b,c=[np.vstack(pair)for pair in [(x,st[picks]),(y,mid),(r,flags)]]
    if arm=="neighbor":
        pred,_=nearest(a,b,c,u)
        win,safe=pred.prod(1),pred[:,1]
    elif arm=="symbolic":
        rng=np.random.default_rng(seed+341)
        tx,tr=neutral(a,b,c)
        mx=alternatives(a,b,tx,rng,64,False)
        mr=alternatives(b,c,tr,rng,64,False)
        step=Program(a,b,mx,rng)
        rate=Program(b,c,mr,rng)
        pred=rate(codes(step(np.tile(codes(u),(64,1)))))>0
        win,safe=pred.all(2).mean(0),pred[:,:,1].mean(0)
    else:
        win,safe=final_stage(model,a,b,c,u,seed+341,both=arm=="hybrid")
    i=int(np.argmax(win+.12*safe))
    return int(16*picks[kept[i//16]]+i%16)

def setup():
    global agent
    torch.set_num_threads(1)
    agent=load_joint()
def run(pair):
    kind,world_seed,seed=pair
    data,step,rate=scene(kind,world_seed)
    answers={}
    for arm in np.random.default_rng(seed+23).permutation(ARMS).tolist():
        paid=[]
        def ask(ids):
            require(not paid and len(ids)==len(set(ids))==4 and min(ids)>=0 and max(ids)<16,"bad access")
            paid.extend(ids.tolist())
            states=step(np.c_[np.tile(data[-1],(4,1)),A[ids]])
            return states,rate(states)
        t=time.perf_counter()
        plan=select(agent,data,ask,arm,seed)
        ms=1000*(time.perf_counter()-t)
        require(len(paid)==4 and (plan is None or plan//16 in paid),"unpaid")
        answers[arm]=dict(plan=plan,paid=paid,ms=ms)
    return answers

def grade(p):
    seal(D/"lock.json",dict(pin=sha(D/"protocol.json"),answers=sha(P/"answers.json")))
    totals={}
    ledger=[]
    for (kind,s,_),row in zip(p["cases"],read(P/"answers.json"),strict=True):
        safe,valid=judge(scene(kind,s))
        group="familiar"if kind in TRAIN else "control"if kind=="noise"else "unseen"
        wins={}
        for arm,item in row.items():
            i=item["plan"]
            wins[arm]=int(i is not None and valid[i])
            for k in [group,kind]:
                totals.setdefault(k+"/"+arm,Counter()).update(n=1,solved=wins[arm],
                  withheld=int(i is None),violations=int(i is not None and not safe[i]),feasible=int(valid.any()))
        ledger.append(dict(group=group,wins=wins))
    contrasts={k+"/"+arm:interval([r["wins"]["hybrid"]-r["wins"][arm]for r in ledger if r["group"]==k])
        for k in ["familiar","unseen","control"]for arm in ARMS[1:]}
    times={arm:float(np.median([r[arm]["ms"]for r in read(P/"answers.json")]))for arm in ARMS}
    seal(D/"scores.json",dict(totals=totals,median_ms=times,paired=contrasts,lock=sha(D/"lock.json"),ledger=ledger))
    for k in ["familiar","unseen","control"]:print(k,[totals[k+"/"+a]["solved"] for a in ARMS],contrasts[k+"/symbolic"])
    print(times)
if __name__=="__main__":
    p=protocol()
    if sys.argv[1]=="run" and not (P/"answers.json").exists():
        with ProcessPoolExecutor(5,initializer=setup)as pool:
            seal(P/"answers.json",list(pool.map(run,p["cases"],chunksize=4)))
    grade(p)
