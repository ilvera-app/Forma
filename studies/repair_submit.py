"""Freeze a repair suggestion for every visible task. The judge lives in a separate process."""
from __future__ import annotations

from collections import Counter
import sys
import time
from pathlib import Path
import math

from forma import amend,lab,repair
from forma.repair import investigate,STRATEGIES,teacher
from forma.paths import read,key,digest,require,seal,sha,atomic,canonical,HOME,MODELS
from forma.perception import Population
from forma.joint import Joint
from .repair_inputs import ROOT,REPORT,PROTOCOL
from .retest import sources

POLICY=Path(__file__).with_name("REPAIR_SCORE.md")


def pins():
    modules=["amend","lab","repair","joint","mind","taste","perception","python_edge","project",
             "concepts","requirements","targets","reason","paths","evidence","inquiry","measure"]
    return dict(code={p:sha(HOME/"forma"/(p+".py"))for p in modules},script=sha(__file__),
        model=sha(MODELS/"denoise.npz"),question=sha(MODELS/"whole.npz"),feel=sha(MODELS/"observers-code-50.npz"),
        budget=64,methods=list(STRATEGIES),data=sha(REPORT/"inventory.json"),
        specification=sha(PROTOCOL),policy=sha(POLICY),development=sha(HOME/"results/denoise/development.json"))


def fit_record(task,prior,mind,panel):
    identity=task["id"]
    result=dict(id=identity,source=digest(task["code"].encode()),original=None,answer=None,
                proposals={},methods={},summary=None,elapsed={})
    try:
        decision=investigate(task["code"],task["name"],task["rows"],budget=64,methods=STRATEGIES,
                             mind=mind,panel=panel,learner=prior)
    except ValueError as error:
        result.update(status="unsupported",reason=str(error)[:200])
        return result
    for name in STRATEGIES:
        change=decision.selection(name)
        choice=decision.decisions[name]
        result["methods"][name]=choice
        if change:
            require(choice["exact"]==digest(change.source.encode())and
                change.source==change.action.apply(task["code"]) and
                decision.final[change.id].matched(decision.expected),"Detached evidence")
            result["proposals"][change.id]=change.source
    record=decision.summary()
    result.update(status="scored",summary=record,elapsed=decision.times)
    return result


def predict():
    meta=read(REPORT/"inventory.json")
    require(meta["visible"]==sha(ROOT/"public.json")and meta["contract"]==sha(PROTOCOL),"Wrong evidence")
    cases=read(ROOT/"public.json")
    profile=pins()
    lock=seal(REPORT/"method.json",profile)
    prior=teacher()
    mind=Joint()
    panel=Population("code")
    started=time.perf_counter()
    first=0
    proofs=[]
    for i,c in enumerate(cases):
        file=ROOT/"predicted"/(str(c["id"])+".json")
        if not file.exists():
            prediction=fit_record(c,prior,mind,panel)
            atomic(file,canonical(dict(prediction,task=key(c),lock=lock)))
        row=read(file)
        require(row["task"]==key(c)and row["lock"]==lock,"Old guess")
        proofs.append(dict(id=c["id"],pin=sha(file)))
        first+=int(row["methods"].get("full",{}).get("decided",False))
        if i%4==0:print("predictions",i+1,round(time.perf_counter()-started,1),flush=True)
    require(pins()==profile and len(proofs)==len(cases),"Changed system")
    seal(REPORT/"committed.json",dict(files=proofs,profile=lock))
    print("sealed",len(proofs),"first proposals",first,flush=True)


if __name__=="__main__":
    predict()
