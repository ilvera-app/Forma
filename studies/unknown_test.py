"""Freeze and replay the unnamed whole-engineer program synthesis challenge."""
from __future__ import annotations

from collections import Counter
import itertools
from pathlib import Path
import random
import sys
import time
import numpy as np

from .unknown import LOCAL,OUT,CONTRACT
from forma import lab,concepts,targets
from forma.engine import Engineer,Settings
from forma.history import History,version
from forma.paths import read,key,digest,require,sha,seal,canonical,HOME
from forma.project import Project
from forma.world import Scene

METHODS=("off","ordered","learned")
BUDGET=1536
WORKERS=4
TASK="Create a new function called respond."


def roster():
    data=read(OUT/"sample.json")
    require(sha(CONTRACT)==data["contract"]and data["data"]==sha(OUT/"data.json"),"Changed study")
    return [rec for rec in data["items"]if rec.get("trial")]


def metadata():
    return dict(script=sha(__file__),budget=BUDGET,methods=list(METHODS),test=sha(OUT/"sample.json"),
                 engine=version(),request=TASK,policy=sha(CONTRACT))


def begin():
    print(len(roster()),seal(OUT/"policy.json",metadata()),flush=True)


def registration():
    require(read(OUT/"policy.json")==metadata(),"Different engineer")
    return sha(OUT/"policy.json")


def case(job,engine,mode):
    j=job["id"]
    f=LOCAL/"questions"/(j+".json")
    require(sha(f)==job["trial"],"Changed exposures")
    rows=read(f)
    tag=key([j,mode])
    folder=LOCAL/"submissions"/tag
    output=folder/"answer.json"
    if output.is_file():
        require(read(output)["task"]==job["trial"] and read(output)["settings"]==sha(OUT/"policy.json"),"Wrong resume")
        return
    p=Project.from_text("new-project",{"README.md":TASK})
    params=tuple(f"x{i}"for i in range(len(rows[0][0])))
    spec=dict(name="respond",parameters=params,examples=rows)
    info=dict(task=job["trial"],settings=sha(OUT/"policy.json"),chosen=None,error=None,examined=0)
    with History.workspace(folder/"history.sqlite",separate=True)as diary:
        require(diary.current is None,"Uncleared attempt")
        start=time.perf_counter()
        try:
            request=engine.work(diary,p,TASK,Settings(new=True,language="off",budget=BUDGET,
                              decompose=mode,dream_steps=1,parallel=1),supplied=[spec],person="public")
            ownership=diary.confirm(request)
            outcome=request.brief
            decision=outcome["decision"]
            selected=decision["chosen"]
            require(outcome["totals"]["evaluated"]<=BUDGET,"Search exceeded budget")
            info.update(status=decision["status"],examined=outcome["totals"]["evaluated"],
                       searched=outcome["totals"]["proposed"],unresolved=decision["reasons"],evidence=ownership,
                       times=request.times)
            if selected:
                require(len(selected["targets"])==1,"Unexpected answer set")
                t=selected["targets"][0]
                body=concepts.Term.read(t["relation"])
                require(t["id"]==body.identity and t["name"]=="respond"and
                        request.files["preview/"+t["path"]].decode()==t["program"],"Unbound emission")
                info["chosen"]=dict(program=t["program"],term=body.code,name=t["name"],params=params)
            view=request.export(folder/"case")
            info["summary"]=sha(view/"summary.json")
        except Exception as e:
            info.update(error=type(e).__name__+": "+str(e)[:320],status="error",chosen=None)
            diary.recover()
        info.update(ms=round(1000*(time.perf_counter()-start),5),audit=diary.audit()["depth"])
    seal(output,info)


def predict(worker):
    fixed=registration()
    engine=Engineer()
    began=time.monotonic()
    for i,job in enumerate(roster()[worker::WORKERS]):
        modes=list(METHODS)
        random.Random(i+901+worker).shuffle(modes)
        for k in modes:case(job,engine,k)
        print(worker,i+1,round(time.monotonic()-began,2),flush=True)
    require(fixed==registration(),"Version changed while running")


def commit():
    pinned=registration()
    offered={}
    for job in roster():
        for k in METHODS:
            tag=key([job["id"],k])
            file=LOCAL/"submissions"/tag/"answer.json"
            row=read(file)
            require(row["settings"]==pinned and row["task"]==job["trial"],"Changed decision")
            if row["chosen"]:
                case=file.parent/"case"
                require(sha(case/"summary.json")==row["summary"] and
                        all(sha(case/f)==v for f,v in row["evidence"]["artifacts"].items()),"Unbound output")
            offered[tag]=sha(file)
    return seal(OUT/"sealed.json",dict(pin=pinned,cases=offered))

def grade(worker):
    fixed=read(OUT/"sealed.json")
    require(fixed["pin"]==registration(),"Old study")
    records=[]
    for job in roster()[worker::WORKERS]:
        j=job["id"]
        a=LOCAL/"questions"/(j+".json")
        b=LOCAL/"withheld"/(j+".json")
        require(job["trial"]==sha(a) and job["grade"]==sha(b),"Different exam")
        seen=read(a)
        hidden=read(b)
        require(not {key(t)for t,y in seen}&{key(t)for t,y in hidden},"Repeated calls")
        words,truth=zip(*[ *seen,*hidden],strict=True)
        base=seen[0][1]
        record=dict(id=j,given=len(seen),test=len(hidden),suite=job["group"],
                 first=all(concepts.same(base,y)for _,y in [*seen,*hidden]),results={})
        for k in METHODS:
            tag=key([j,k])
            file=LOCAL/"submissions"/tag/"answer.json"
            require(fixed["cases"][tag]==sha(file),"Different implementation")
            answer=read(file)
            v=answer["chosen"]
            report=dict(answered=bool(v),status=answer["status"],error=answer.get("error"),ms=answer["ms"],
                        work=answer["examined"],presented=False,later=0,matched=False)
            if v:
                t=concepts.Term.read(v["term"])
                unit=targets.Unit(v["name"],v["params"],t,words)
                require(unit.text()==v["program"],"Unexpected source")
                # Split batches without changing their order or restarting search.
                outputs=[]
                receipts=[]
                for first in range(0,len(words),12):
                    item=targets.Unit(unit.name,unit.names,unit.term,words[first:first+12])
                    (out,),cost=targets.guest().evaluate([item])
                    if out is None:outputs.extend([None]*len(item.inputs))
                    else:outputs.extend(out)
                    receipts.append(cost)
                flags=[concepts.same(v1,y) for v1,y in zip(outputs,truth,strict=True)]
                predicted=concepts.execute(t,words)
                consistent=predicted is not None and key(predicted)==key(outputs)
                report.update(presented=all(flags[:len(seen)]),later=sum(flags[len(seen):]),
                    public_or_execution_failure=not all(flags[:len(seen)]),consistent=consistent,execution=receipts,
                    matched=all(flags)and consistent,executed=key(outputs))
            record["results"][k]=report
        records.append(record)
    print(worker,seal(LOCAL/f"grade-{worker}.json",dict(stamp=sha(OUT/"sealed.json"),code=sha(__file__),rows=records)))


def summarize(rows):
    x=dict(n=len(rows),constant=sum(t["first"]for t in rows),later=sum(t["test"]for t in rows))
    for k in METHODS:
        v=[t["results"][k]for t in rows]
        x[k]=dict(suggested=sum(q["answered"]for q in v),observed=sum(q["presented"]for q in v),
              solved=sum(q["matched"]for q in v),calls=sum(q["later"]for q in v),
              errors=Counter(q["error"]for q in v if q["error"]),status=Counter(q["status"]for q in v),
              cost=sum(q["work"]for q in v),ms=np.percentile([q["ms"]for q in v],[50,95]).tolist())
    return x


def report():
    pin=commit()
    cases=[]
    files=[]
    for j in range(WORKERS):
        path=LOCAL/f"grade-{j}.json"
        data=read(path)
        require(data["code"]==sha(__file__)and data["stamp"]==pin,"Changed judge")
        cases.extend(data["rows"]);files.append(sha(path))
    require(len(cases)==len({t["id"]for t in cases})==len(roster()),"Missing results")
    scores=summarize(cases)
    print(scores)
    print(seal(OUT/"result.json",dict(pin=pin,grading=files,n=54,available=len(cases),analysis=scores,
            groups=[summarize([t for t in cases if t["suite"]==e])for e in (1,2)],
            note="Anonymous examples from bounded file prefixes. Local strict scoring.")))


if __name__=="__main__":
    if sys.argv[1]=="begin":begin()
    if sys.argv[1]=="predict":predict(int(sys.argv[2]))
    if sys.argv[1]=="commit":print(commit())
    if sys.argv[1]=="grade":grade(int(sys.argv[2]))
    if sys.argv[1]=="report":report()
