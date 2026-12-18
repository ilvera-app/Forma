"""Time the deployed interface. Read test targets only after local checkpoints are sealed."""
from discovery.experience_store import ExperienceStore,torch,np
from evaluation.terminal_owner import WORLDS,draw
from evaluation.shared_world import case
from evaluation.extra_sensors import owner
from forma.paths import *
import secrets,time,sys
D=HOME/"results/experience/live"
P=STATE/"experience/live"
def design():
    path=D/"design.json"
    files=[sha(q)for q in [__file__,HOME/"discovery/experience_store.py",P.parent/"partner.pt",P.parent/"nearby.pt",
       HOME/"discovery/consolidate.py",HOME/"discovery/world_memory.py"]]
    if not path.exists():
        seal(path,dict(files=files,systems=[[name,secrets.randbits(51)+(1<<59)]for name in WORLDS for _ in range(3)],
            goal="A persistent stream with four visits and a restart after every visit. No training on test queries. Measure full state on 12-step tests and single-request wall time."))
    s=read(path)
    if s["files"]!=files:
        patch=read(D/"timing-format.json")
        require(s["files"][1:]==files[1:]and s["files"][0]==patch["before"]and files[0]==patch["after"],"version")
    return s
def queries(k,i):return draw(k,i,i+11922,160,12,True)[0]
def predict(engine,j,k,i):
    v=engine.forecast(str(j),*queries(k,i))
    return ((v>0).long()@(1<<torch.arange(6))).tolist()
def run(s):
    torch.set_num_threads(1)
    t=time.perf_counter()
    engine=ExperienceStore()
    timing=dict(load=time.perf_counter()-t)
    output={}
    previous=0
    for target in [32,128,512,2048]:
        records=[]
        results=[]
        for j,(k,i) in enumerate(s["systems"]):
            start=time.perf_counter()
            examples=[(*x,y)for t in range(3,7)for x,y in [draw(k,i,i+previous*100+t,(target-previous)//4,t)]]
            collected=time.perf_counter()
            require(engine.update(str(j),examples,steps=128)==target,"episode count")
            fit=time.perf_counter()
            results.append(predict(engine,j,k,i))
            records.append([collected-start,fit-collected])
        previous=target
        output[str(target)]=results
        t=time.perf_counter()
        engine.save(P/f"session-{target}.pt")
        engine=ExperienceStore.load(P/f"session-{target}.pt")
        timing[target]=dict(collect_fit_median=np.median(records,0).tolist(),collect_fit_p90=np.quantile(records,.9,axis=0).tolist(),
                            restart=time.perf_counter()-t)
        require(results==[predict(engine,j,k,i)for j,(k,i)in enumerate(s["systems"])],"restart drift")
        print(target,timing[target],flush=True)
    seal(D/"lock.json",dict(version=key(s),answers=seal(P/"answers.json",output),models=[sha(P/f"session-{n}.pt")for n in output]))
    speed={}
    for budget in (0,96,512):
        durations=[]
        for k,seed in read(D.parent/"batch-design.json")["jobs"][::16]:
            visible,fn=owner(k,seed)
            t=time.perf_counter()
            engine.choose(*visible,observe=fn,budget=budget)
            durations.append(time.perf_counter()-t)
        speed[budget]=dict(median_ms=1000*np.median(durations),p90_ms=1000*np.quantile(durations,.9),n=len(durations))
    save(D/"timing.json",dict(steps={str(k):v for k,v in timing.items()},speed=speed))
    print(speed)
def score(s):
    lock=read(D/"lock.json")
    require(lock["version"]==key(s)and lock["answers"]==sha(P/"answers.json"),"lock")
    valid=read(P/"answers.json")
    y=np.stack([draw(k,i,i+11922,160,12,True)[1]for k,i in s["systems"]])
    actual=(y>0).astype(int)@(1<<np.arange(6))
    diff=actual[:,:160]!=actual[:,160:]
    report={}
    prev=None
    for n in (32,128,512,2048):
        hit=actual==np.array(valid[str(n)])
        report[n]=dict(exact=float(hit.mean()),paired=float((hit[:,:160]&hit[:,160:])[diff].mean()),
            previous_lost=int((prev&~hit).sum())if prev is not None else 0,new_wins=int((hit&~prev).sum())if prev is not None else 0)
        prev=hit
    print(report)
    seal(D/"scores.json",report)
if __name__=="__main__":
    s=design()
    if sys.argv[1]=="run":run(s)
    score(s)
