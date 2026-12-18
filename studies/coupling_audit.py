"""Independent replay of public observations and final-cohort scores."""
import json,zlib,random
from collections import Counter
from forma.paths import *
from forma import dynamics as d,grounded as g
from . import coupling,coordination,coordinates,routing
from .coupling_owner import challenges

def equivalent(a,b):
    if b is None:return False
    todo=[(0,0)]
    visited=set()
    while todo:
        x,y=todo.pop()
        if (x,y) in visited:continue
        visited.add((x,y))
        if a.output[x]!=b.output[y]:return False
        todo.extend(zip(a.transitions[x],b.transitions[y],strict=True))
    return True

def check(i,rows,points):
    env,encoding=routing.device(i)
    goals=challenges(44971+i,env)
    truth=d.Dynamics(tuple(encoding[y] for y in env.output),env.transitions)
    seen=set(tuple(x) for k in rows.values() for x,y in k["records"])
    require(all(x not in seen for x,_ in goals),"Seen start")
    paths=d.judge_paths(3,128,excluded=seen,seed=122917+i,shortest=14,longest=32)
    for name,k in rows.items():
        data=k["records"]
        require(len(data)==len(set(tuple(x) for x,y in data))==k["added"]<=384 and
                sum(len(x) for x,y in data)==k["steps"]<=2000,"Incorrect cost")
        require(all(truth.forecast(x)==y for x,y in data),"Wrong training label")
        model=d.Dynamics.restore(k["model"]) if k["model"] else None
        bad=sum(not model or model.forecast(x)!=y for x,y in data)
        require(k["conflicts"]==bad,"Invalid contradiction count")
        p=points[name]
        require(p["exact"]==equivalent(truth,model),"Equivalence mismatch")
        require(p["hits"]==sum(bool(model and model.forecast(x)==truth.forecast(x)) for x in paths),
                "Incorrect forecast")
        attempts=passed=0
        if model and not bad:
            decoded=d.Dynamics(tuple(encoding.index(y) for y in model.output),model.transitions)
            for x,needs in goals:
                plan=d.policy(decoded,[x],needs,[0,1,2],limit=5)["plan"]
                if not plan:continue
                attempts+=1
                end=x
                while plan and not plan["stop"]:
                    end+=(plan["action"],)
                    plan=plan["after"].get(str(env.forecast(end)))
                require(len(end)-len(x)<=5,"Exceeded limit")
                passed+=int(bool(plan and all(env.forecast(end+t.test) in t.values for t in needs)))
        require((attempts,passed)==(p["offered"],p["passed"]),"Goal replay mismatch")

def main():
    report={}
    for mod,n in ((coupling,72),(coordination,96),(coordinates,36),(routing,48)):
        folder=mod.OUT
        lock=read(folder/"lock.json")
        require(mod.sources()==lock["sources"] and len(lock["archives"])==n,"Source or coverage mismatch")
        scores=read(folder/"scores.json")
        total=0
        for i in range(n):
            path=folder/("frozen" if mod==coupling else "")/f"{i:02}.z"
            require(sha(path)==lock["archives"][str(i)],"Corrupt archive")
            rows=json.loads(zlib.decompress(path.read_bytes()))
            total+=len(rows)
            if mod==routing:check(i,rows,scores[i])
        report[mod.__name__]=dict(archives=n,conditions=total,scores=sha(folder/"scores.json"),
                                  summary=sha(folder/"summary.json"),manifest=sha(folder/"lock.json"))
    out=coupling.OUT
    seal(out/"audit.json",dict(script=sha(__file__),studies=report,final_replayed=48*3,
        trace=sha(out/"trace.json"),restart=sha(out/"restart.json")))
    print(report.keys(),"verified")

if __name__=="__main__":main()
