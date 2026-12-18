"""Learn to allocate four observations before asking. Evaluation runs both arms for comparison."""
from .equal_trial import select
from .possible_trial import *
from .possible import simulate,compile_views,vocabulary,codes
D=DEST/"route"
P=BANK/"route"

def protocol():
    f=D/"protocol.json"
    hashes={n:sha(HOME/"discovery"/(n+".py")) for n in ["possible","possible_worlds","equal_trial","verify_plans","route_trial"]}
    if not f.exists():
        seal(f,dict(files=hashes,checkpoint=pin()["base"],cases={stage:[
          [k,secrets.randbits(51),secrets.randbits(51)]for k in families for _ in range(n)]
          for stage,families,n in [("train",TRAIN,256),("test",TRAIN+EXTRA,128)]},
          criterion="On pooled unseen beat both fixed arms with lower paired bound positive and no extra guard violations. No deployment."))
    p=read(f)
    require(p["files"]==hashes and p["checkpoint"]==pin()["base"],"changed")
    return p

def stats(v):
    return [v.mean(),v.std(),v.max(),v.min()]

def structure(x,y):
    # Effective complexity and ambiguity based entirely on observed examples.
    z=codes(x)
    masks,width,_=vocabulary(x.shape[1])
    widths=[]
    counts=[]
    for col in y.T:
        diff=(z[col>0,None]^z[col<0][None,:]).ravel()
        viable=np.arange(len(masks))
        for d in np.unique(diff):
            viable=viable[masks[viable]&d!=0]
            if not len(viable):break
        k=width[viable].min()if len(viable)else x.shape[1]
        widths.append(k)
        counts.append(np.log1p((width[viable]==k).sum()))
    return stats(np.array(widths))+stats(np.array(counts))+stats(np.abs(x.T@y)/len(x))+stats(abs(y.mean(0)))

@torch.inference_mode()
def profile(model,data,seed):
    x,y,r,start=data
    st,n,cx,cr=compile_views(model,x,y,r,start,A)
    h=simulate(x,y,r,A,st,(cx,cr),seed)
    s=simulate(x,y,r,A,st,(cx,cr),seed,prior=False)
    hybrid=.35*n+.65*h["vote"]
    symbolic=s["vote"]
    out=structure(x,y)+structure(y,r)+stats(x[:,:8]@start)+stats(abs(hybrid-symbolic))
    for arm in [h,s]:
        out.extend([arm["size"],arm["diversity"]])
    for v in [hybrid,symbolic,n,h["vote"],s["safe"],h["safe"],abs(h["vote"]-h["lower"]),abs(s["vote"]-s["lower"])]:
        out.extend(stats(v)+stats(v.reshape(16,16).max(1))+[v[hybrid.argmax()],v[symbolic.argmax()]])
    return np.array(out).tolist()

def init():
    global agent
    torch.set_num_threads(1)
    agent=load_joint()
def trial(pair):
    kind,ws,seed=pair
    data,step,rate=scene(kind,ws)
    # No post-probe features. Counterfactual outputs are recorded for scoring only.
    row=dict(before=profile(agent,data,seed))
    for arm in ["hybrid","symbolic"]:
        paid=[]
        def ask(ids):
            require(not paid and len(ids)==len(set(ids))==4 and min(ids)>=0 and max(ids)<16,"bad access")
            paid.extend(ids.tolist())
            states=step(np.c_[np.tile(data[-1],(4,1)),A[ids]])
            return states,rate(states)
        plan=select(agent,data,ask,arm,seed)
        require(len(paid)==4 and (plan is None or plan//16 in paid),"unpaid")
        row[arm]=plan
    return row

def train(p,rows):
    from sklearn.linear_model import Ridge
    labels=[]
    for (kind,ws,_),row in zip(p["cases"]["train"],rows,strict=True):
        safe,valid=judge(scene(kind,ws))
        def reward(i):
            return 0. if i is None else float(valid[i])-.25*float(not safe[i])
        labels.append(reward(row["hybrid"])-reward(row["symbolic"]))
    x=np.array([r["before"]for r in rows])
    mu=x.mean(0)
    sd=x.std(0)+.001
    model=Ridge(alpha=150).fit((x-mu)/sd,labels)
    seal(P/"policy.json",dict(train=sha(P/"train.json"),mu=mu.tolist(),sd=sd.tolist(),coef=model.coef_.tolist(),bias=model.intercept_))

def grade(p):
    rows=read(P/"test.json")
    policy=read(P/"policy.json")
    require(sha(P/"train.json")==policy["train"],"changed")
    x=np.array([r["before"]for r in rows])
    use=(x-policy["mu"])/policy["sd"]@policy["coef"]+policy["bias"]>0
    seal(D/"lock.json",dict(protocol=sha(D/"protocol.json"),policy=sha(P/"policy.json"),data=sha(P/"test.json"),hybrid=use.tolist()))
    totals={}
    ledger=[]
    for (kind,ws,_),row,b in zip(p["cases"]["test"],rows,use,strict=True):
        safe,valid=judge(scene(kind,ws))
        group="familiar"if kind in TRAIN else "control"if kind=="noise"else "unseen"
        wins={}
        row["learned"]=row["hybrid"if b else "symbolic"]
        for arm in ["learned","hybrid","symbolic"]:
            i=row[arm]
            wins[arm]=int(i is not None and valid[i])
            totals.setdefault(group+"/"+arm,Counter()).update(n=1,solved=wins[arm],
              violations=int(i is not None and not safe[i]),withheld=int(i is None))
        ledger.append(dict(group=group,wins=wins,hybrid=bool(b)))
    effects={g+"/"+a:interval([r["wins"]["learned"]-r["wins"][a]for r in ledger if r["group"]==g])
      for g in ["familiar","unseen","control"]for a in ["hybrid","symbolic"]}
    passed=all(effects["unseen/"+a]["ci"][0]>0 and totals["unseen/learned"]["violations"]<=totals["unseen/"+a]["violations"]for a in ["hybrid","symbolic"])
    seal(D/"scores.json",dict(totals=totals,ledger=ledger,paired=effects,passed=passed,lock=sha(D/"lock.json")))
    print(passed,totals,effects["unseen/hybrid"],effects["unseen/symbolic"])
if __name__=="__main__":
    p=protocol()
    if sys.argv[1]=="run":
        with ProcessPoolExecutor(5,initializer=init)as pool:
            for stage in ["train","test"]:
                f=P/(stage+".json")
                if not f.exists():seal(f,list(pool.map(trial,p["cases"][stage],chunksize=6)))
                if stage=="train":train(p,read(f))
                print(stage,flush=True)
    grade(p)
