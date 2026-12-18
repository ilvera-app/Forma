"""Independent transition tests. All hidden outcomes are produced without a Forma operator."""
from __future__ import annotations

import itertools
from collections import Counter
import random
from pathlib import Path
import sys
import time
import numpy as np

from .motion import CACHE,OUT
from forma import induction,lab,motion,sequence,loop,targets,trajectory,partition,concepts,fold,python_edge,quality,imagine
from forma.concepts import Term,arg,literal,same
from forma.paths import read,key,digest,require,sha,seal,HOME

LOCAL=CACHE/"branches"
DEST=OUT/"branches"
ARMS=("base","learned","ordered")
BUDGET=1536
WORKERS=4
SIZE=120


def signature():
    return dict(script=sha(__file__),contract=sha(Path(__file__).with_name("CONDITIONAL_TEST.md")),
          engine={m.__name__:sha(m.__file__)for m in (loop,targets,trajectory,partition,concepts,
                     fold,python_edge,quality,imagine)},model=sha(HOME/"models/whole.npz"))


def draw(i):
    gen=random.Random(92113+327*i)
    action=gen.sample(range(11),2)
    group=i//30
    p=gen.choice((0,1))
    if group==0:a=p;b=gen.choice((1-p,2,3,4,5))
    if group==1:a=gen.choice((6,7,8,9,10,11));b=gen.choice((0,1,2,3,4,5))
    if group==2:a=gen.choice((12,13,14,15,16,17));b=gen.choice((2,3,4,5))
    if group==3:a,b=gen.sample(range(6,18),2)
    return dict(operands=(a,b),comparison=gen.choice(("lt","gt","eq")),actions=action)


def act(rule,u,x):
    features=[u,x,0,1,-1,2,abs(u),abs(x),-u,-x,x+u,u-x,u%2,x%2,x//2,u//2,u+1,x+1]
    a,b=[features[k]for k in rule["operands"]]
    flag={"lt":a<b,"gt":a>b,"eq":a==b}[rule["comparison"]]
    possibilities=[x,u,u+x,u-x,x-u,u+1,u-1,u+2,0,min(u,x),max(u,x)]
    return possibilities[rule["actions"][0 if flag else 1]]


def run(rule,w):
    state=0
    for v in w:state=act(rule,state,v)
    return state


def schedule():
    inputs=[]
    raw=[]
    for i in range(SIZE):
        code=draw(i)
        words=trajectory.positions()
        readings=[run(code,w)for w in words]
        rows=trajectory.pairs(words,readings)
        require(not rows.get("conflict"),"Incorrect initial state")
        kept=rows["observed"]
        gen=random.Random(9671+5001*i)
        seen={tuple(a)for a,y in kept}
        pairs=[]
        while len(pairs)<128:
            u,x=gen.randint(-30,30),gen.randint(-15,15)
            if (u,x)in seen:continue
            seen.add((u,x))
            pairs.append([u,x])
        hold=[[gen.randint(-12,12)for _ in range(k)]for k in range(10,34)]
        require(not set(map(tuple,words))&set(map(tuple,hold)),"Duplicate observation")
        inputs.append(dict(index=i,public=seal(LOCAL/"work"/f"{i}.json",kept),
               hidden=seal(LOCAL/"grading"/f"{i}.json",dict(machine=code,steps=pairs,streams=hold))))
        raw.append(key(code))
    print("different",len(set(raw)),seal(DEST/"protocol.json",dict(roster=inputs,pin=signature())),flush=True)


def slots(worker):
    fixed=read(DEST/"protocol.json")
    require(fixed["pin"]==signature(),"Different machinery")
    return fixed["roster"][worker::WORKERS]


def choice(rows,brain,mode):
    sit=imagine.Situation(rows)
    start=time.perf_counter()
    if mode=="base":
        plans,_=quality.plan(brain,sit,"",None,budget=BUDGET,
                            models=(quality.default_models()[0],brain.branch("survive")))
        items=plans.matches
        stats=dict(evaluated=plans.evaluated,offered=plans.offered)
    else:
        items,stats=partition.infer(sit,brain,budget=BUDGET,learned=mode=="learned")
    require(stats["evaluated"]<=BUDGET,"Over budget")
    proposal=None
    if items:
        step=items[0].t
        require(all(same(step.solve(row),y)for row,y in rows),"Invalid transition")
        term=Term("accumulate",(arg(0),literal(0),step.substitute([arg(15),arg(14)])))
        source=python_edge.definition("run",("xs",),term)
        proposal=dict(step=step.code,term=term.code,text=source)
    return dict(proposal=proposal,effort=stats,ms=round(1000*(time.perf_counter()-start),5))


def predict(worker):
    brain=trajectory.model()
    start=time.perf_counter()
    for j,row in enumerate(slots(worker)):
        i=row["index"]
        f=LOCAL/"work"/f"{i}.json"
        require(sha(f)==row["public"],"Changed evidence")
        source=read(f)
        path=LOCAL/"entries"/f"{i}.json"
        if path.is_file():
            require(read(path)["protocol"]==sha(DEST/"protocol.json"),"Unpinned input")
            continue
        arms=[*ARMS]
        random.Random(i+319).shuffle(arms)
        results={m:choice(source,brain,m)for m in arms}
        seal(path,dict(results=results,index=i,protocol=sha(DEST/"protocol.json"),given=len(source)))
        if j%5==4:print(worker,j+1,round(time.perf_counter()-start,1),flush=True)


def commit():
    hashes=[sha(LOCAL/"entries"/f"{i}.json")for i in range(SIZE)]
    require(read(DEST/"protocol.json")["pin"]==signature(),"Different release")
    return seal(DEST/"decisions.json",dict(pin=sha(DEST/"protocol.json"),files=hashes))

def judge(worker):
    fixed=read(DEST/"decisions.json")
    records=[]
    programs={}
    for task in slots(worker):
        i=task["index"]
        f=LOCAL/"entries"/f"{i}.json"
        g=LOCAL/"grading"/f"{i}.json"
        require(sha(f)==fixed["files"][i] and sha(g)==task["hidden"],"Changed evidence")
        answers=read(f)
        goal=read(g)
        rule=goal["machine"]
        labels=[act(rule,a,b)for a,b in goal["steps"]]
        output=[run(rule,w)for w in goal["streams"]]
        inputs=tuple([w]for w in goal["streams"])
        for arm,record in answers["results"].items():
            candidate=record["proposal"]
            report=dict(index=i,family=i//30,given=answers["given"],strategy=arm,target=key(rule),
                        offered=bool(candidate),ms=record["ms"],evaluated=record["effort"]["evaluated"],
                        tested=record["effort"]["offered"],single=0,whole=0,joint=False)
            if candidate:
                step=Term.read(candidate["step"])
                term=Term.read(candidate["term"])
                computed=concepts.execute(step,goal["steps"])
                unit=targets.Unit("run",("xs",),term,inputs)
                require(unit.text()==candidate["text"],"Incorrect emission")
                inner=concepts.execute(term,inputs)
                report.update(single=sum(int(same(a,b))for a,b in zip(computed or [],labels)),
                    receipt=unit.receipt(),want=output,simulated=inner)
                programs[unit.receipt()]=unit
            records.append(report)
    group=list(programs)
    execution=[]
    replies={}
    for k in range(0,len(group),14):
        ids=group[k:k+14]
        batch=[programs[v]for v in ids]
        outputs,cost=targets.guest().evaluate(batch)
        execution.append(dict(keys=ids,receipt=cost))
        replies.update(zip(ids,outputs,strict=True))
    for report in records:
        if not report["offered"]:continue
        output=replies[report["receipt"]]
        count=sum(int(same(a,b))for a,b in zip(output or [],report["want"]))
        report.update(actual=output,whole=count,replayed=output is not None and key(report["simulated"])==key(output),
                      joint=report["single"]==128 and count==24 and key(report["simulated"])==key(output))
    print(worker,seal(LOCAL/f"grade-{worker}.json",dict(stamp=sha(DEST/"decisions.json"),records=records,
                calls=execution,script=sha(__file__))),flush=True)


def stats(rows):
    return dict(count=len(rows),answered=sum(t["offered"]for t in rows),
               steps=sum(t["single"]==128 for t in rows),whole=sum(t["whole"]==24 for t in rows),
               both=sum(t["joint"]for t in rows),checked=sum(t.get("replayed",False)for t in rows),
               evaluations=sum(t["evaluated"]for t in rows),proposed=sum(t["tested"]for t in rows),
               ms=np.percentile([t["ms"]for t in rows],[50,95]).tolist())


def report():
    pin=commit()
    cases=[]
    keys=[]
    for i in range(WORKERS):
        p=LOCAL/f"grade-{i}.json"
        group=read(p)
        require(group["stamp"]==pin and group["script"]==sha(__file__),"Changed comparison")
        cases.extend(group["records"])
        keys.append(sha(p))
    require(len(cases)==len({(r["strategy"],r["index"])for r in cases})==SIZE*3,"Missing cases")
    results={}
    for m in ARMS:
        rows=[t for t in cases if t["strategy"]==m]
        unique=list({t["target"]:t for t in rows}.values())
        results[m]=dict(all=stats(rows),distinct=stats(unique),
                          style=[stats([t for t in rows if t["family"]==j])for j in range(4)])
        print(m,results[m]["all"],results[m]["distinct"]["both"],flush=True)
    print(seal(DEST/"outcomes.json",dict(pin=pin,grading=keys,comparisons=results)),flush=True)


if __name__=="__main__":
    if sys.argv[1]=="setup":schedule()
    if sys.argv[1]=="predict":predict(int(sys.argv[2]))
    if sys.argv[1]=="commit":print(commit())
    if sys.argv[1]=="judge":judge(int(sys.argv[2]))
    if sys.argv[1]=="report":report()
