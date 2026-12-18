"""Execution owner. Workers receive only available interventions, followed by paid answers."""
from .environments import *
from .latent import *
from collections import Counter,defaultdict
import subprocess,time,datetime

MODES=["direct","mixed","conditional"]
ARMS=["one_at_time","ridge","nearest","random","coverage","fixed_axes","scratch","transfer"]
BUDGET=24
SHARDS=4


def data(tag):
    f=DATA/f"{tag}.json"
    require(sha(f)==read(OUT/f"{tag}-data.json")["table"],"Changed evidence")
    return read(f)


def fit():
    from sklearn.ensemble import ExtraTreesClassifier
    x=[]
    y=[]
    for row in data("train"):
        w=row["out"]
        x.extend(factors({b:w[b]for b in FIRST}))
        y.extend(influence(w))
    learner=ExtraTreesClassifier(n_estimators=48,max_depth=7,min_samples_leaf=6,random_state=7331,n_jobs=1)
    learner.fit(x,y)
    return learner


def transform(mode,salt):
    rng=random.Random(salt)
    if mode=="direct":return IDS
    if mode=="mixed":
        axes=BITS.copy()
        for _ in range(32):
            a,b=rng.sample(range(N),2)
            axes[a]^=axes[b]
        return coords(axes)
    p=IDS.copy()
    for _ in range(5):
        a,b,c=rng.sample(BITS,3)
        p=np.where((p&a!=0)&(p&b!=0),p^c,p)
    require(len(set(p))==U,"Bad wiring")
    return p


def tasks():
    valid=[]
    for tag in ["test",*PROJECTS]:
        for row in data(tag):
            seed=int(key(["blinded-1",row["group"],row["id"]])[:13],16)
            available=[x for x in range(U)if x not in FIRST]
            random.Random(seed).shuffle(available)
            for mode in MODES:
                mapping=transform(mode,seed)
                valid.append(dict(domain=row["group"],episode=row["id"],style=mode,answers=[row["out"][i]for i in mapping],
                                  available=available[64:],unseen=available[:64],permutation=[int(i)for i in mapping]))
    random.Random(147533).shuffle(valid)
    return valid


def freeze():
    require(not set(TRAIN)&set(TEST),"Same group")
    seal(OUT/"before.json",dict(files=fingerprint(),arms=ARMS,budget=BUDGET,modes=MODES,
         samples=64,targets=12,versions=[sha(OUT/f"{t}-data.json")for t in ("train","test",*PROJECTS)],
         timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),
         protocol="Measure exact outputs, also unseen strings, and inverse goals after the model is locked. Separate synthetic interface changes from ordinary use."))
    print("sealed")


def fingerprint():
    return {f.name:sha(f)for f in (HOME/"discovery").glob("*.py")if f.stem in ("environments","mechanism","latent","review")}


def worker():
    model=fit()
    while True:
        msg=sys.stdin.buffer.readline()
        if not msg:break
        info=json.loads(msg)
        result={}
        def query(arm):
            def ask(x):
                print(json.dumps([arm,int(x)]),flush=True)
                return json.loads(sys.stdin.buffer.readline())
            return ask
        for arm in ("random","coverage","fixed_axes","scratch","transfer"):
            method="uniform"if arm=="random"else arm
            obs,log,prog=process(query(arm),info["available"],method,BUDGET,model if arm=="transfer"else None)
            predictions=render(prog)
            require(all(predictions[i]==v for i,v in obs.items()),"Inconsistent internal model")
            result[arm]=dict(pred=predictions,program=prog,queries=list(obs),history=log)
            if arm=="random":
                result["one_at_time"]=dict(pred=simple(obs),queries=FIRST)
                result["nearest"]=dict(pred=[obs[min(obs,key=lambda a:int(DIST[x,a]))] for x in range(U)],queries=list(obs))
                result["ridge"]=dict(pred=classifier(obs),queries=list(obs))
            if arm=="transfer":
                result["ridge_same_calls"]=dict(pred=classifier(obs),queries=list(obs))
                result["axes_same_calls"]=dict(pred=render(induce(obs,False)[0]),queries=list(obs))
        sys.stdout.buffer.write(canonical(result)+b"\n")
        sys.stdout.buffer.flush()


def trial(j):
    from pathlib import Path
    require(read(OUT/"before.json")["files"]==fingerprint(),"Changed protocol")
    rows=tasks()
    with subprocess.Popen([sys.executable,"-B","-u","-m","discovery.review","worker"],stdin=subprocess.PIPE,stdout=subprocess.PIPE)as p:
        for i in range(j,len(rows),SHARDS):
            f=DATA/"trials"/f"{i:04}.json"
            if f.exists():continue
            r=rows[i]
            p.stdin.write(canonical(dict(available=r["available"]))+b"\n")
            p.stdin.flush()
            observed=defaultdict(list)
            while True:
                out=json.loads(p.stdout.readline())
                if type(out)is dict:break
                arm,x=out
                require(x in FIRST+r["available"] and x not in observed[arm]and len(observed[arm])<BUDGET,"Over budget")
                p.stdin.write(canonical(r["answers"][x])+b"\n")
                p.stdin.flush()
                observed[arm].append(x)
            require(len(observed)==5 and all(len(q)==BUDGET and q==out[a]["queries"]for a,q in observed.items()),"Budget mismatch")
            require(all(not set(v["queries"])&set(r["unseen"]) for v in out.values()),"Leaked configuration")
            seal(f,dict(evidence=key(r),output=out))
            if (i//SHARDS)%25==0:print(j,i,flush=True)
        p.stdin.close()
    require(p.returncode==0,"Worker error")


def grade():
    rows=tasks()
    files=[DATA/"trials"/f"{i:04}.json" for i in range(len(rows))]
    hashes=[sha(f)for f in files]
    seal(OUT/"trial-lock.json",dict(files=hashes,protocol=sha(OUT/"before.json")))
    totals=defaultdict(lambda:defaultdict(Counter))
    ledger=[]
    for i,(r,f)in enumerate(zip(rows,files)):
        d=read(f)
        require(key(r)==d["evidence"] and sha(f)==hashes[i],"Changed world")
        y=r["answers"]
        record=dict(index=i,domain=r["domain"],episode=r["episode"],style=r["style"],scores={})
        for arm,o in d["output"].items():
            pred=o["pred"]
            seen={y[x] for x in o["queries"]}
            c=Counter(worlds=1,n=64,goals=12)
            c["seen"]=len(o["queries"])
            c["exact"]=sum(y[x]==pred[x]for x in r["unseen"])
            c["unseen"]=sum(y[x]not in seen for x in r["unseen"])
            c["novel"]=sum(y[x]==pred[x]and y[x]not in seen for x in r["unseen"])
            c["whole"]=int(pred==y)
            for x in r["unseen"][:12]:
                target=y[x]
                candidates=[v for v in range(U)if pred[v]==target]
                optimum=min(v.bit_count()for v in range(U)if y[v]==target)
                if candidates:
                    pick=min(candidates,key=lambda v:(v.bit_count(),v))
                    c["offers"]+=1
                    if y[pick]==target:
                        c["achieved"]+=1
                        c["optimal"]+=int(pick.bit_count()==optimum)
                    else:c["bad"]+=1
            if "history"in o:
                c["surprises"]=sum(a["surprise"]for a in o["history"])
                c["invented"]=sum(int(x).bit_count()>1 for x in o["program"]["axes"])
                c["rules"]=len(o["program"]["rules"])
                c["coupled"]=sum(r0["mask"].bit_count()>1 for r0 in o["program"]["rules"])
            record["scores"][arm]=c
            for group in (r["style"],r["style"]+"/"+r["domain"],r["style"]+("/projects"if r["domain"]in PROJECTS else "/stdlib")):
                totals[group][arm].update(c)
        ledger.append(record)
    seal(OUT/"performance.json",dict(totals=totals,ledger=ledger,sources=sha(OUT/"trial-lock.json")))
    for mode in MODES:print(mode,{k:round(v["exact"]/v["n"],3)for k,v in totals[mode].items()})


if __name__=="__main__":
    cmd=sys.argv[1]
    if cmd=="freeze":freeze()
    elif cmd=="worker":worker()
    elif cmd=="grade":grade()
    else:trial(int(cmd))
