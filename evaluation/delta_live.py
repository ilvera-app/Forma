"""Uncached comparison with the previous solver on the same JSON-enabled QuixBugs subset."""
from discovery.consequence_search import *
from discovery.joint_python import run,make,mutations
from discovery.joint_repair import evaluate_tasks
from discovery.joint_core import Core
from evaluation.delta_human import load
from evaluation.joint_bugs import design,F as ORIGINAL
import time,sys,warnings,random
F=P/"live"
R=D/"live"
ARMS=["previous","scratch","stable","online"]
def predict():
    p=design()
    seal(R/"protocol.json",dict(files=[sha(__file__),sha(HOME/"discovery/consequence_search.py"),key(p),
            sha(D/"stable.json")],arms=ARMS,probes=128,passes=3,criterion="same 128 individual public checks, including invalid edits. Repeat timings with balanced order, exclude grade."))
    records={}
    timings=[]
    for repeat in range(3):
        models=dict(previous=Core(read(STATE/"joint-v1/model4.json")["state"]),scratch=load("scratch"),
                    stable=load("stable"),online=load("online"))
        pending=[]
        for i,job in enumerate(p["jobs"]):
            path=ORIGINAL/"public"/(job["name"]+".json")
            require(sha(path)==job["public"],"changed")
            task=read(path)
            src,public=task["source"],task["examples"]
            arms=ARMS.copy()
            random.Random(i+repeat*579).shuffle(arms)
            row={}
            for arm in arms:
                started=time.perf_counter()
                if arm=="previous":
                    old=evaluate_tasks(models[arm],src,public)
                    answer=dict(edits=old["edits"],cost=old["checks"])
                else:
                    fn=make(src)
                    baseline=[run(fn,p)for p in public]
                    bits=[int(ok)for ok,_,_ in baseline]
                    visits=[list(lines)for _,lines,_ in baseline]
                    ops=[e for e in mutations(src)if any(e["line"]in v and not y for v,y in zip(visits,bits))]
                    cost=[0]
                    def probe(ids):
                        if cost[0]>=128:return None
                        try:fn=make(patch(src,[ops[j]for j in ids]))
                        except (SyntaxError,TypeError,ValueError):
                            cost[0]+=1
                            return None
                        result=[]
                        for p0 in public:
                            if cost[0]>=128:return result,False
                            ok,_,_=run(fn,p0)
                            cost[0]+=1
                            result.append(int(ok))
                            if not ok:return result,False
                        return result,True
                    def charged(ids):
                        if cost[0]>=128:raise StopIteration()
                        return probe(ids)
                    # Allow at most one program per unit of budget. Stop on exhaustion.
                    try:
                        ans,batch=solve(models[arm],src,(bits,visits),ops,charged,128)
                    except StopIteration:
                        ans,batch=dict(choice=[]),None
                    answer=dict(edits=[ops[j]for j in ans["choice"]],cost=cost[0])
                    if arm=="online"and batch:
                        pending.append(batch)
                        if len(pending)>=5:learn(models[arm],pending);pending=[]
                require(answer["cost"]<=128,"limit")
                row[arm]=answer
                timings.append(dict(i=i,repeat=repeat,arm=arm,seconds=time.perf_counter()-started))
            if not repeat:records[job["name"]]=row
            else:require(key(records[job["name"]])==key(row),"inconsistent")
    seal(F/"out.json",records)
    if not (R/"time.json").exists():seal(R/"time.json",timings)
    seal(R/"lock.json",dict(pred=key(records),protocol=sha(R/"protocol.json")))
def grade():
    rows=read(F/"out.json")
    require(key(rows)==read(R/"lock.json")["pred"],"predictions")
    results=[]
    for job in design()["jobs"]:
        name=job["name"]
        data=read(ORIGINAL/"public"/(name+".json"))
        private=ORIGINAL/"private"/(name+".json")
        require(sha(private)==job["hidden"],"hidden")
        hidden=read(private)
        fn=make(data["source"])
        broken=any(not run(fn,p,120000)[0]for p in hidden)
        result=dict(name=name)
        for arm,o in rows[name].items():
            f=make(patch(data["source"],o["edits"]))
            solved=bool(o["edits"]and broken and all(run(f,p,120000)[0]for p in data["examples"]+hidden))
            result[arm]=dict(strict=int(solved),checks=o["cost"])
        results.append(result)
    times=read(R/"time.json")
    summary={}
    for arm in ARMS:
        seconds=[sum(t["seconds"]for t in times if t["arm"]==arm and t["repeat"]==r)for r in range(3)]
        summary[arm]=dict(strict=sum(r[arm]["strict"]for r in results),checks=sum(r[arm]["checks"]for r in results),
                          seconds=seconds,median=float(np.median(seconds)))
    print(summary)
    seal(R/"scores.json",dict(results=results,summary=summary))
if __name__=="__main__":
    warnings.simplefilter("ignore")
    if sys.argv[1]=="run":predict()
    grade()
