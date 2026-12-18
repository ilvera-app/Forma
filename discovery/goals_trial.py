"""Goal identification on new requests after the state models are locked."""
from .core_trial import *
from .intent_probe import infer
from .reason import plans
from .device import task,tests,assess

DEST=OUT/"revision"/"goals"
CHECKS=[0,12,16,20,24]
def prepare():
    path=DEST/"protocol.json"
    if not path.exists():
        seal(path,dict(seed=secrets.randbits(52),checks=CHECKS,trial=sha(OUT/"revision"/"predictions.json"),
             files={s:sha(HOME/"discovery"/(s+".py"))for s in ["intent_probe","goals_trial","reason","device"]}))
    pin=read(path)
    require(all(sha(HOME/"discovery"/(s+".py"))==v for s,v in pin["files"].items()),"changed protocol")
    require(pin["trial"]==sha(OUT/"revision"/"predictions.json"),"changed models")
    return pin

def problem(i,style,pin):
    seed=read(OUT/"revision"/"protocol.json")["seeds"][i]
    _,_,_,_,device,_,_,_=task(seed,style)
    rng=random.Random(pin["seed"]+i)
    goals,opt=tests(rng,device,8)
    return device,goals,opt,rng

def trial(i):
    pin=prepare()
    for style in ["same","drift"]:
        name=f"{style}/{i:03}.json"
        file=CACHE/"revision"/name
        require(sha(file)==read(OUT/"revision"/"predictions.json")[name],"changed device predictions")
        model=unpack(read(file)["reply"]["result"]["revised"]["24"][0])
        device,goals,opt,rng=problem(i,style,pin)
        outputs=defaultdict(list)
        for g in goals:
            start,mask,want,guard,prefer,desired,cost=g
            # One admissible outcome, no proof or action path. May be hypothetical.
            example=(rng.randrange(4096)&~(mask|guard))|want|(start&guard)
            seed=rng.randrange(2**30)
            for strategy in ["active","single"]:
                calls=[]
                def rate(middle,end):
                    calls.append([middle,end])
                    if ((middle^start)|(end^start))&guard or (end&mask)!=want:return None
                    return -2*((end^desired)&prefer).bit_count()
                trace=infer(start,example,cost,rate,seed,strategy)
                require(len(calls)==len(trace),"unpaid question")
                for b in CHECKS:
                    outputs[f"{strategy}/{b}"].append(dict(goal=trace[min(b,len(trace)-1)],paid=min(b+1,len(trace))))
        results={}
        for arm,values in outputs.items():
            inferred=[r["goal"]for r in values]
            results[arm]=dict(values=values,paths=plans(model,inferred))
        # Upper bound with directly supplied intents. Never used for fitting.
        results["given"]=dict(values=[dict(goal=g,paid=0)for g in goals],paths=plans(model,goals))
        seal(CACHE/"goals"/name,dict(proposals=results,protocol=sha(DEST/"protocol.json")))

def grade():
    pin=prepare()
    lock={f"{style}/{i:03}.json":sha(CACHE/"goals"/style/f"{i:03}.json")for i in range(64)for style in ["same","drift"]}
    seal(DEST/"predictions.json",lock)
    total=defaultdict(Counter)
    for name,h in lock.items():
        style,s=name.split("/")
        i=int(s.split(".")[0])
        device,goals,opt,rng=problem(i,style,pin)
        f=CACHE/"goals"/name
        require(sha(f)==h,"prediction moved")
        for arm,r in read(f)["proposals"].items():
            c=total[style+"/"+arm]
            for z in assess(device,goals,opt,r["paths"]):c.update(z)
            for g,q in zip(goals,r["values"],strict=True):
                x,m,w,v,p,d,cost=g
                a,b,t,u,e,f0,_=q["goal"]
                ok=(u==v and (m|v)==(b|v)and (t&~v)==(w&~v))
                c["hard"]+=int(ok)
                c["equivalent"]+=int(ok and (e&~v)==(p&~v)and (f0&~v)==(d&~v))
                c["paid"]+=q["paid"]
    seal(DEST/"scores.json",total)
    for k,c in total.items():print(k,c["equivalent"],c["solved"],c["optimal"],c["unsafe"])
if __name__=="__main__":
    prepare()
    if sys.argv[1]=="run":
        with ProcessPoolExecutor(5)as pool:list(pool.map(trial,range(64)))
    grade()
