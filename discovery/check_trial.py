"""Unseen-device challenge including rare deviations outside the local law class."""
from .core_trial import *
from .device import task,tests,assess
from .challenge import cautious,discover,reason,revised
TARGET=OUT/"challenge"
STORE=CACHE/"challenge"
CONDITIONS=STYLES+["exception"]
def design():
    path=TARGET/"protocol.json"
    files={s:sha(HOME/"discovery"/(s+".py"))for s in ["reason","revision","challenge","device","check_trial","core_trial"]}
    if not path.exists():
        seal(path,dict(seeds=[secrets.randbits(52)for _ in range(48)],files=files,arms=["cautious","revised","scratch"],
             conditions=CONDITIONS,cap=96,measure="valid plans, guard violations, rejected goals, calls including challenges"))
    p=read(path)
    require(p["files"]==files,"study changed")
    return p

def instance(seed,style):
    past,pool,g,opt,m,h,k,w=task(seed,style)
    if style=="exception":
        r=random.Random(seed+1)
        for row in m:
            if np.array_equal(row,np.arange(4096)):continue
            bits=sum(1<<j for j in r.sample(range(12),5))
            v=r.randrange(4096)&bits
            row[(np.arange(4096)&bits)==v]^=1<<r.randrange(12)
        g,opt=tests(r,m,8)
        pool=[x for x in pool if x not in {q[0]for q in g}]
    return past,pool,g,opt,m,h

def run(i):
    p=design()
    for style in CONDITIONS:
        f=STORE/style/f"{i:03}.json"
        if f.exists():continue
        past,pool,g,opt,m,h=instance(p["seeds"][i],style)
        old=discover(sum(past,[]))
        res={}
        for arm in p["arms"]:
            calls=[]
            def ask(a,x):
                require(x in pool and len(calls)<96 and (a,x)not in calls,"invalid probe")
                calls.append((a,x))
                return int(m[a,x])
            rng=i+214892
            trace=[]
            if arm=="cautious":model,paths,trace=cautious(old,pool,ask,g,rng)
            elif arm=="scratch":model,paths,_,_=reason(None,pool,ask,g,arm,BUDGET,rng)["96"]
            else:model,paths,_,_=revised(old,pool,ask,g,BUDGET,rng)["96"]
            res[arm]=dict(calls=calls,trace=trace,paths=paths,model=base64.b64encode(zlib.compress(model.astype("<u2").tobytes(),1)).decode())
        seal(f,dict(reply=res,goal=key(g),pin=sha(TARGET/"protocol.json")))
def grade():
    pin=design()
    lock={f"{s}/{i:03}.json":sha(STORE/s/f"{i:03}.json")for s in CONDITIONS for i in range(len(pin["seeds"]))}
    seal(TARGET/"lock.json",lock)
    total=defaultdict(Counter)
    ledger=[]
    for name,hsh in lock.items():
        style,s=name.split("/")
        i=int(s.split(".")[0])
        f=STORE/name
        r=read(f)
        past,pool,g,opt,m,h=instance(pin["seeds"][i],style)
        require(sha(f)==hsh and r["goal"]==key(g)and r["pin"]==sha(TARGET/"protocol.json"),"stale outputs")
        for arm,a in r["reply"].items():
            require(all(x in pool and x not in h for j,x in a["calls"])and len(a["calls"])<=96,"calls")
            correct=np.array_equal(unpack(a["model"]),m)
            c=Counter(calls=len(a["calls"]),n=1,exact=int(correct),released=int(any(a["paths"])),false_release=int(not correct and any(a["paths"])))
            for z in assess(m,g,opt,a["paths"]):c.update(z)
            total[style+"/"+arm].update(c)
            ledger.append(dict(style=style,index=i,arm=arm,stats=c))
    seal(TARGET/"results.json",dict(totals=total,ledger=ledger,lock=sha(TARGET/"lock.json")))
    for name,t in total.items():print(name,t["solved"],t["unsafe"],t["abstain"],t["false_release"],round(t["calls"]/t["n"],1))
if __name__=="__main__":
    design()
    if sys.argv[1]=="run":
        with ProcessPoolExecutor(6)as pool:list(pool.map(run,range(48)))
    grade()
