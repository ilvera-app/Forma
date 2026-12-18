"""Verify every charged observation and compare solutions individually, not just totals."""
from collections import Counter,deque
from statistics import median
import json,zlib,sys
from forma import dynamics as d,reflex,intuition
from forma.paths import *
from . import intuition_owner as start, guard_owner as confirm, transfer_owner as transfer
ROOT=start.ROOT


def equivalent(m,p):
    if not p:return False
    seen={(0,0)}
    q=deque(seen)
    while q:
        i,j=q.popleft()
        if m.output[i]!=p.output[j]:return False
        for v in zip(m.transitions[i],p.transitions[j],strict=True):
            if v not in seen:
                q.append(v)
                seen.add(v)
    return True


def compare(owner,group,ref):
    folder=owner.ROOT/group
    s=read(folder/"scores.json")
    lock=read(folder/"lock.json")
    require(owner.sources()==lock["sources"]==read(owner.ROOT/"before.json")["sources"],"Mixed sources")
    require(len(s)==owner.TOTAL[group],"Missing systems")
    comparisons={arm:Counter()for arm in owner.ARMS[group]}
    totals={arm:Counter()for arm in comparisons}
    ratios={arm:[] for arm in comparisons}
    for i,rec in enumerate(s):
        p=folder/f"{i:02}.z"
        h=lock["archives"][str(i)]
        require(sha(p)==h and key(owner.grade(group,i,h))==key(rec),"Scores changed")
        doc=json.loads(zlib.decompress(p.read_bytes()))
        m=owner.device(group,i)
        teacher=rec["rows"][ref]
        for name,c in comparisons.items():
            r=rec["rows"][name]
            k=doc[name]["packet"]
            require(len({tuple(x)for x,y in k["records"]})==len(k["records"])==k["added"]<=384 and
                   sum(len(x)for x,y in k["records"])==k["steps"]<=2000,"Incorrect effort")
            pred=d.Dynamics.restore(k["model"]) if k["model"] else None
            require(equivalent(m,pred)==r["exact"],"Wrong graph grade")
            totals[name].update({a:b for a,b in r.items() if type(b)==int})
            ratios[name].append(teacher["wall"]/r["wall"])
            c["graph_changed"]+=int(r["graph"]!=teacher["graph"])
            c["trace_changed"]+=int(k["records"]!=doc[ref]["packet"]["records"])
            c["lost_exact"]+=int(r["exact"]<teacher["exact"])
            c["lost_forecasts"]+=sum(x=="1" and y!="1" for x,y in zip(teacher["forecasts"],r["forecasts"]))
            c["lost_goals"]+=sum(x=="+" and y!="+" for x,y in zip(teacher["results"],r["results"]))
            c["new_wrong"]+=sum(x!="!" and y=="!" for x,y in zip(teacher["results"],r["results"]))
            c["goals_changed"]+=sum(x!=y for x,y in zip(teacher["results"],r["results"]))
            c["faster"]+=int(r["wall"]<teacher["wall"])
            c["won"]+=int(r["passed"]>teacher["passed"])
            c["lost"]+=int(r["passed"]<teacher["passed"])
            c["strategy_"+str(r["choice"])]+=1
    summary=read(folder/"summary.json")["all"]
    for arm,c in comparisons.items():
        require(totals[arm]==summary[arm],"Invalid aggregate")
        c["median_speedup"]=median(ratios[arm])
        c["speedup"]=summary[ref]["wall"]/summary[arm]["wall"]
        c["cpu_speedup"]=summary[ref]["cpu"]/summary[arm]["cpu"]
    result=dict(reference=ref,checks=comparisons,count=len(s),scores=sha(folder/"scores.json"),
                summary=sha(folder/"summary.json"),manifest=sha(folder/"lock.json"),audit=sha(__file__))
    seal(folder/"audit.json",result)
    print(group,[(a,round(c["speedup"],2),c["lost_goals"],c["new_wrong"],c["trace_changed"])
            for a,c in comparisons.items()],flush=True)


def warm():
    folder=ROOT/"warm"
    before=read(folder/"before.json")
    require(before["planner"]==sha(reflex.__file__) and before["script"]==sha(HOME/"studies/warm.py")
            and before["source"]==key(read(ROOT/"mixed/lock.json")),"Warm source mismatch")
    rows=read(folder/"scores.json")
    valid=[r for r in rows if not r["held"]]
    report=read(folder/"summary.json")
    require(len(rows)==96 and len(valid)==report["models"],"Coverage")
    for field in ("requests","wrong","correct","abstained","compile","alternate_contracts"):
        require(sum(r[field] for r in valid)==report[field],"Count mismatch")
    for method,total in report["timing"].items():
        require(sum(median(r["timers"][method]) for r in valid)==total,"Timing mismatch")
    seal(folder/"audit.json",dict(script=sha(__file__),rows=sha(folder/"scores.json"),
            summary=sha(folder/"summary.json"),source=sha(folder/"before.json")))

if __name__=="__main__":
    if sys.argv[1]=="warm":warm()
    else:
        o={"first":start,"check":confirm,"transfer":transfer}[sys.argv[1]]
        for group in o.TOTAL:compare(o,group,"guard" if o==transfer else "teacher" if group=="mixed" else "pair")
