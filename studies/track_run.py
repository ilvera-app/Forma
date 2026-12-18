"""Answer each fresh practice module without opening the omitted test methods or solution."""
from __future__ import annotations

from collections import Counter
import json
import random
from pathlib import Path
import sys
import time
import numpy as np

from .track import ROOT,OUT,STUDY
from forma import lab
from forma.engine import Engineer,Settings
from forma.history import History,version
from forma.paths import read,key,digest,require,sha,seal,canonical,HOME
from forma.project import Project
from forma.world import Scene

METHODS=("work","pursue")
BUDGET=1536
WORKERS=4


def roster():
    data=read(OUT/"population.json")
    require(sha(OUT/"data.json")==data["source"]and sha(STUDY)==read(OUT/"data.json")["contract"],"Different tasks")
    return [v for v in data["record"]if not v["skip"]]


def lock():
    return dict(model=version(),study=sha(STUDY),source=sha(__file__),budget=BUDGET,options=list(METHODS),
        inputs=sha(OUT/"population.json"),literal_only=True,release=False)


def policy():
    require(read(OUT/"setting.json")==lock(),"Unpinned procedure")
    return sha(OUT/"setting.json")


def location(item,method):
    return ROOT/"runs"/item["id"]/method


def inputs(item):
    path=ROOT/"questions"/(item["id"]+".json")
    require(sha(path)==item["question"],"Different visible calls")
    return read(path)


def respond(item,agent,method,pin):
    public=inputs(item)
    folder=location(item,method)
    output=folder/"decision.json"
    if output.exists():
        r=read(output)
        require(r["settings"]==pin and r["task"]==item["question"],"Different policy")
        return
    t=time.perf_counter()
    project=Project.from_text("exercise",{public["path"]:public["source"]})
    request=public["task"]
    path=public["path"]
    result=dict(task=item["question"],settings=pin,source=project.revision,selected=None,
           path=None,tests=None,frozen_test=project.manifest[path],error=None)
    with History.workspace(folder/"history.sqlite",separate=True)as db:
        require(db.current is None,"Previous interrupted attempt")
        try:
            procedure=getattr(agent,method)
            response=procedure(db,project,request,Settings(new=True,budget=BUDGET),protected=[path],person="owner")
            bound=db.confirm(response)
            Scene.verify(json.loads(response.files["world.json"]))
            record=response.brief
            decision=record["decision"]
            selected=decision.get("chosen")
            work=record.get("totals",{}).get("evaluated",0)
            if method=="pursue":
                attempts=record["attempts"]
                work=sum((row.get("work")or{}).get("evaluated",0)for row in attempts)
                require(len([row for row in attempts if row["stage"]in ("first","reconsider")])<=2,"Extra work")
                result.update(earlier=attempts[0]["status"],stages=[x["stage"]for x in attempts],
                         fresh=record["observations"],components=record["conditions"])
            require(work<=BUDGET*(2 if method=="pursue"else 1),"Out of budget")
            result.update(status=decision["status"],reasons=decision["reasons"],cost=work,verified=bound)
            previews=[v for v in response.files if v.startswith("preview/")]
            require(project.manifest[path]==digest(public["source"].encode())and "preview/"+path not in previews,
                    "Test changed")
            if selected:
                require(len(previews)==1 and len(selected.get("targets",[]))==1,"Unexpected answer format")
                choice=selected["targets"][0]
                body=response.files[previews[0]].decode()
                require(previews[0]=="preview/"+choice["path"]and body==choice["program"],
                        "Bound output differs from printed program")
                result.update(selected=digest(body.encode()),path=choice["path"],function=choice["name"],
                                 tests="unchanged")
            else:require(not previews,"Published a held program")
            saved=response.export(folder/"submitted")
            result["summary"]=sha(saved/"summary.json")
        except Exception as e:
            result.update(status="error",selected=None,error=type(e).__name__+": "+str(e)[:160])
            db.recover()
        result.update(ms=round(1000*(time.perf_counter()-t),5),depth=db.audit()["depth"])
    seal(output,result)


def predict(worker):
    fixed=policy()
    start=time.perf_counter()
    engine=Engineer()
    for i,job in enumerate(roster()[worker::WORKERS]):
        order=list(METHODS)
        random.Random(i+701+worker).shuffle(order)
        for k in order:respond(job,engine,k,fixed)
        print(worker,i+1,round(time.perf_counter()-start,1),flush=True)
    require(fixed==policy(),"Engine changed")


def commit():
    fixed=policy()
    offers={}
    for task in roster():
        for k in METHODS:
            directory=location(task,k)
            file=directory/"decision.json"
            record=read(file)
            require(record["settings"]==fixed and record["task"]==task["question"],"Incorrect response")
            if record["selected"]:
                reports=directory/"submitted"
                require(sha(reports/"summary.json")==record["summary"]and
                        all(sha(reports/p)==v for p,v in record["verified"]["artifacts"].items()),
                        "Changed program")
            offers[key((task["id"],k))]=sha(file)
    return seal(OUT/"commit.json",dict(pin=fixed,records=offers))

def grade(worker):
    fixed=read(OUT/"commit.json")
    require(fixed["pin"]==policy(),"Unknown model")
    values=[]
    for job in roster()[worker::WORKERS]:
        info=inputs(job)
        hidden=ROOT/"later"/(job["id"]+".json")
        require(job["evaluation"]==sha(hidden),"Different judge data")
        private=read(hidden)
        exposed=private["initial"]
        unseen=private["hidden"]
        require(not {key(x)for x,_ in exposed}&{key(x)for x,_ in unseen},"Repeated data")
        calls,expected=zip(*lab.typed_rows([*exposed,*unseen]),strict=True)
        study=dict(task=job["id"],presented=len(exposed),later=len(unseen),methods={})
        for method in METHODS:
            folder=location(job,method)
            path=folder/"decision.json"
            require(sha(path)==fixed["records"][key((job["id"],method))],"Different choice")
            last=read(path)
            row={k:last.get(k)for k in ("status","earlier","cost","ms","depth","error","fresh","stages")}
            row.update(proposed=bool(last["selected"]),right_module=False,public=False,accepted=False,later_passes=0)
            if row["proposed"]:
                root=folder/"submitted"
                artifact=root/"preview"/last["path"]
                require(sha(artifact)==last["selected"]and last["frozen_test"]==digest(info["source"].encode()),
                        "Unexpected source")
                row["right_module"]=last["path"]==private["path"]and last["function"]==private["name"]
                if row["right_module"]:
                    raw=artifact.read_bytes().decode("utf-8")
                    (out,),cost=lab.execute([raw],private["name"],list(calls),mode="exact",exact_types=True)
                    require(out.source==last["selected"],"Mismatched execution")
                    flags=[observed["ran"]and key(observed["value"])==key(y)
                           for observed,y in zip(out.results,expected)]
                    flags.extend([False]*(len(expected)-len(flags)))
                    row.update(recheck=out.summary(),effort=cost,public=all(flags[:len(exposed)]),
                        accepted=all(flags),later_passes=sum(flags[len(exposed):]))
            study["methods"][method]=row
        values.append(study)
    print(worker,seal(ROOT/f"review-{worker}.json",dict(pin=sha(OUT/"commit.json"),script=sha(__file__),rows=values)))


def report():
    stamp=commit()
    cases=[]
    files=[]
    for i in range(WORKERS):
        p=ROOT/f"review-{i}.json"
        data=read(p)
        require(data["pin"]==stamp and data["script"]==sha(__file__),"Changed comparison")
        cases.extend(data["rows"]);files.append(sha(p))
    require(len(cases)==len({t["task"]for t in cases})==len(roster()),"Lost result")
    results={}
    for m in METHODS:
        rows=[t["methods"][m]for t in cases]
        results[m]=dict(status=Counter(r["status"]for r in rows),
               submitted=sum(t["proposed"]for t in rows),module=sum(t["right_module"]for t in rows),
               observed=sum(t["public"]for t in rows),passed=sum(t["accepted"]for t in rows),
               later=sum(t["later_passes"]for t in rows),errors=Counter(t["error"]for t in rows if t["error"]),
               attempted=sum(t["cost"]or 0 for t in rows),ms=np.percentile([t["ms"]for t in rows],[50,95]).tolist(),
               depth=np.percentile([t["depth"]for t in rows],[50,95]).tolist(),
               renewed=sum("reconsider"in(t["stages"]or [])for t in rows))
        print(m,results[m],flush=True)
    paired=Counter(str([m for m in METHODS if row["methods"][m]["accepted"]])for row in cases)
    print(paired,seal(OUT/"result.json",dict(pin=stamp,review=files,n=len(read(OUT/"population.json")["record"]),
            eligible=len(cases),outcome=results,comparison=paired,shown=sum(t["presented"]for t in cases),
            available=sum(t["later"]for t in cases),
            meaning="Partial exercises. Includes neither full repository runs nor unrecoverable calls.")))


if __name__=="__main__":
    if sys.argv[1]=="setup":print(seal(OUT/"setting.json",lock()))
    if sys.argv[1]=="predict":predict(int(sys.argv[2]))
    if sys.argv[1]=="commit":print(commit())
    if sys.argv[1]=="grade":grade(int(sys.argv[2]))
    if sys.argv[1]=="report":report()
