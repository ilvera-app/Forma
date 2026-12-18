"""Separate acquisition from adaptive code completion and held-out execution."""
from collections import Counter
import sys,random,subprocess
from forma.paths import *
from forma.operations import operation,parse
from forma import lab
from .operation_prior import PRIOR
from .horizon_sources import OUT,ROOT
D=OUT/"links"
C=ROOT/"links/completion.json"
ARMS=("fixed","wide","adaptive","cautious")


def sources():
    files=["forma/operations.py","studies/operation_worker.py","studies/operation_owner.py","studies/operation_prior.py",
           "studies/horizon_measure.py","forma/targets.py","forma/lab.py","forma/adaptive.py","forma/paths.py"]
    return dict({f:sha(HOME/f)for f in files},corpus=sha(C),index=sha(PRIOR))


def visible(t):
    return t["rows"][:min(8,len(t["rows"])//2)]


def run(j,tasks):
    rng=random.Random(598213+j)
    stamps={}
    with subprocess.Popen([sys.executable,"-B","-m","studies.operation_worker"],stdin=subprocess.PIPE,stdout=subprocess.PIPE)as p:
        p.stdin.write(canonical(read(PRIOR))+b"\n")
        p.stdin.flush()
        for i in range(j,len(tasks),4):
            task=tasks[i]
            f=D/f"{i:04}.json"
            if f.exists():
                stamps[str(i)]=sha(f)
                continue
            public=visible(task)
            job={k:task[k] for k in ("brief","name","hole","kind","masked")}
            results={}
            order=list(ARMS)
            rng.shuffle(order)
            for a in order:
                x=dict(job=job,arm=a,visible=public)
                p.stdin.write(canonical(x)+b"\n")
                p.stdin.flush()
                r=json.loads(p.stdout.readline())
                if r.get("code"):require(r["receipt"]==key(public),"Unreported observations")
                results[a]=r
            stamps[str(i)]=seal(f,dict(public=key(public),results=results,build=key(sources())))
            if len(stamps)%10==0:print(j,len(stamps),flush=True)
        p.stdin.close()
    require(p.returncode==0,"Worker error")
    seal(D/f"part{j}.json",dict(stamps=stamps,sources=sources()))


def grade(tasks):
    log={}
    for j in range(4):
        packet=read(D/f"part{j}.json")
        require(packet["sources"]==sources(),"Different build")
        log.update(packet["stamps"])
    seal(D/"lock.json",log)
    totals={a:Counter()for a in ARMS}
    scores=[]
    all_cases=[]
    for i,t in enumerate(tasks):
        f=D/f"{i:04}.json"
        doc=read(f)
        require(sha(f)==log[str(i)]and doc["build"]==key(sources()),"Changed prediction")
        proposals=doc["results"]
        original=operation(*parse(t["raw"],t["hole"])[2:])
        checks={}
        for arm,p in proposals.items():
            code=p.get("code")
            if code and code not in checks:
                checks[code]=len(all_cases)
                all_cases.append((code,t["name"],[x for x,y in t["rows"]]))
        scores.append(dict(index=i,package=t["package"],kind=t["kind"],original=original,
            guesses={a:p.get("op")for a,p in proposals.items()},checks={a:checks.get(p.get("code"))for a,p in proposals.items()}))
    batches,stats=lab.group(all_cases,size=16)
    for t,s in zip(tasks,scores):
        proposals=read(D/f"{s['index']:04}.json")["results"]
        s["status"]={}
        for arm,p in proposals.items():
            j=s["checks"][arm]
            status="error"if "error"in p else "hold" if j is None else "pass" if batches[j].matched([y for x,y in t["rows"]])else "wrong"
            s["status"][arm]=status
            out=totals[arm]
            out[status]+=1
            out["exact"]+=int(status=="pass"and s["guesses"][arm]==s["original"])
            out["prior"]+=int(p.get("first")==s["original"])
            out["expanded"]+=int(len(p.get("steps",[]))>1)
            out["work"]+=p.get("work",0)
            out["ns"]+=p.get("ns",0)
    print(totals)
    seal(D/"scores.json",scores)
    seal(D/"summary.json",dict(totals=totals,replay=stats))


if __name__=="__main__":
    cmd=sys.argv[1]
    tasks=read(C)["tasks"]
    if cmd=="freeze":
        seal(D/"before.json",dict(sources=sources(),arms=ARMS,n=len(tasks),public="half or eight",method="first ranked survivor"))
    else:
        require(read(D/"before.json")["sources"]==sources(),"Different trial")
        if cmd=="grade":grade(tasks)
        else:run(int(cmd),tasks)
