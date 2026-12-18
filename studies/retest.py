"""Replay a new release on the old whole-agent task manifest. Never use as an independent score."""
from __future__ import annotations

import sys
import time
from pathlib import Path
from collections import Counter
import numpy as np
from forma.engine import Engineer,Settings
from forma.history import History
from forma.paths import HOME,STATE,MODELS,read,sha,key,save,seal,require,component_name,atomic
from forma.project import Project
from forma.concepts import Term,same
from forma.targets import Unit,guest

BASE=STATE/"evaluation/first"
PUBLIC=BASE/"problems.json"
RESERVED=BASE/"reserved/later.json"


def sources():
    files=[*sorted((HOME/"forma").glob("*.py")),*sorted((HOME/"forma").glob("*.cjs")),
           *sorted((HOME/"forma").glob("*.html")),*sorted(MODELS.glob("*.npz")),*sorted(MODELS.glob("*.json"))]
    return {f.relative_to(HOME).as_posix():sha(f)for f in files}


def freeze(name):
    folder=HOME/"results"/component_name(name)
    src=sources()
    lock=seal(folder/"revision.json",dict(files=src,public=sha(PUBLIC),older=sha(HOME/"results/first/lock.json"),
                           harness=sha(__file__),comparison="retest",budget=320))
    initial=read(HOME/"results/first/lock.json")["files"]
    for k,h in src.items():
        if initial.get("Forma/"+k)!=h:
            dest=folder/"changes"/k
            if not dest.exists():
                atomic(dest,(HOME/k).read_bytes())
            require(sha(dest)==h,"Revision changed")
    return lock


def run(name,subset=None):
    lock=freeze(name)
    folder=STATE/"evaluation"/name
    engine=Engineer()
    responses=[]
    began=time.monotonic()
    for j,item in enumerate(read(PUBLIC)):
        i=item["id"]
        if subset and i not in subset:
            continue
        dest=folder/"journal"/f"{i}.sqlite"
        snapshot=folder/"runs"/f"{i}.json"
        if snapshot.exists():
            result=read(snapshot)
            require(result["lock"]==lock and result["id"]==i and result["public"]==key(item),"Partial stale run")
            responses.append(result)
            continue
        project=Project.from_text("task-"+str(i),{"README.md":item["prompt"]})
        params=[f"x{k}"for k in range(len(item["rows"][0][0]))]
        supplied=[dict(name=item["name"],parameters=params,examples=item["rows"])]
        with History(dest)as history:
            history.recover()
            require(history.current is None,"Use a new name after an interrupted export")
            start=time.perf_counter()
            record=dict(id=i,public=key(item),lock=lock,program=None,term=None,name=item["name"],parameters=params,
                       binary=False,decided=False)
            try:
                result=engine.live(history,project,item["prompt"],Settings(new=True,budget=320,dream_steps=1),
                                   supplied=supplied,person="public")
                d=result.brief["decision"]
                choice=d["chosen"]
                record.update(decision=d["status"],costs=result.times,reasons=d["reasons"],
                              unknown=d["general_correctness"],budget=result.brief["totals"]["evaluated"])
                if choice:
                    selected,=choice["targets"]
                    record.update(program=selected["program"],term=selected["relation"],decided=True,
                          binary=bool(result.brief["targets"][0]["wasm"].get("equivalent")))
            except Exception as err:
                record.update(decision="runtime error",error=type(err).__name__,reason=str(err)[:240])
                history.recover()
            record.update(ms=(time.perf_counter()-start)*1000,trace=history.audit()["head"])
        save(snapshot,record)
        responses.append(record)
        if (j+1)%40==0:
            print(name,j+1,round(time.monotonic()-began,1),Counter(r['decision']for r in responses),flush=True)
    require(freeze(name)==lock,"Code changed during evaluation")
    seal(folder/"forecasts.json",responses)


def grade(name):
    folder=STATE/"evaluation"/component_name(name)
    report=HOME/"results"/name
    lock=sha(report/"revision.json")
    responses=read(folder/"forecasts.json")
    require(len(responses)==161 and read(BASE/"assignment.json")["reserved"]==sha(RESERVED),"Mismatched grading set")
    hidden={r["id"]:r["later"]for r in read(RESERVED)if not r["unsupported"]}
    results=[]
    units=[]
    for r,item in zip(responses,read(PUBLIC),strict=True):
        require(r["public"]==key(item)and r["lock"]==lock,"Receipt mismatch")
        if r["decided"]:
            rows=item["rows"]+hidden[item["id"]]
            u=Unit(r["name"],r["parameters"],Term.read(r["term"]),[a for a,y in rows])
            require(u.text()==r["program"],"Incorrect unit")
            units.append((u,r,rows))
    def check(v):
        replies,note=guest().evaluate([item[0]for item in v])
        if note["state"]!="ran"and len(v)>1:
            check(v[:len(v)//2])
            check(v[len(v)//2:])
            return
        for (_,r,rows),reply in zip(v,replies,strict=True):
            r.update(solved=bool(reply is not None and all(same(v,y)for v,(_,y)in zip(reply,rows,strict=True))),
                     ran=reply is not None,verified=note["program"])
    for i in range(0,len(units),20):
        check(units[i:i+20])
    summary=dict(population=len(read(RESERVED)),eligible=len(responses),attempted=len(units),
                 solved=sum(r.get("solved",False)for r in responses),binary=sum(r["binary"]for r in responses),
                 statuses=dict(Counter(r["decision"]for r in responses)),
                 timing_ms=np.percentile([r["ms"]for r in responses],[50,95]).tolist(),
                 lock=lock,choices=sha(folder/"forecasts.json"))
    summary.update(false=summary["attempted"]-summary["solved"])
    save(report/"whole.json",dict(summary=summary,records=[{k:v for k,v in r.items()if k not in ("program","term")} for r in responses]))
    print(name,summary,flush=True)


if __name__=="__main__":
    name=sys.argv[1]
    if "judge"not in sys.argv:
        run(name)
    if "predict"not in sys.argv:
        grade(name)
