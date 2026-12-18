"""Repeat a local project trial at fixed cost. Prior exposed observations are diagnostic only."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import time

from .project_predict import ROOT,REPORT,LIMITS,Monitor,reveal
from .resume_sweep import observations
from forma.engine import Engineer
from forma.history import History,version
from forma.paths import HOME,component_name,read,sha,key,require,seal,save
from forma.sweep import SearchLimits
from forma.survey import Readings


def compare(first,second):
    a=first.brief
    b=second.brief
    old={x["subject"]:{**x,"selected":False} for x in a["detected"]}
    new={x["subject"]:x for x in b["detected"]}
    require(key(a["source"])==key(b["source"]) and key(old)==key(new)
           and len(a["detected"])==len(old)==len(b["detected"]),"Reported differences changed")
    left,right=[json.loads(t.files["inspection.json"])for t in (first,second)]
    require(key(left["inventory"])==key(right["inventory"]) and
           key(left["protocols"])==key(right["protocols"]),"Different sources")
    records=observations(left)
    require(key(records)==key(observations(right)),"Different findings on cache reuse")
    return dict(measured=len(records),signature=key(records),selected=sum(t["selected"]for t in a["detected"]),
             ordering_changes=sum(x["subject"]!=y["subject"]for x,y in zip(a["detected"],b["detected"])))


def run(name,source,trial,*,limits=LIMITS):
    task=ROOT/component_name(source)/component_name(name)
    out=REPORT/name/component_name(trial)
    folder=ROOT/"attempts"/name/trial
    policy=seal(out/"protocol.json",dict(framework=sha(__file__),scope=sha(task/"inputs.json"),
        versions=version(),limits=limits.__dict__,exposure="repeated after seeing previous aggregate and failures",
        rules=[sha(Path(__file__).with_name(k)) for k in ("WORKSHOP.md","WORKSHOP_POLICY.md")]))
    timer=Monitor()
    timer.sampler.start()
    start=time.monotonic()
    p=reveal(task)
    after=time.monotonic()
    engine=Engineer()
    reader=Readings()
    try:
        with History(folder/"operations.sqlite")as db:
            require(db.current is None,"Use a new name")
            def update(k,t):
                if "/" not in k or int(k.split("/")[0])%10==0:print(name,k,t,flush=True)
            result=engine.sweep(db,p,limits=limits,reader=reader,notify=update)
            elapsed=time.monotonic()-start
            view=db.confirm(result)
            where=result.export(folder/"submitted")
            decision=seal(out/"prediction.json",dict(policy=policy,scope=view,elapsed=elapsed,load=after-start,
                         times=result.times,source=sha(where/"summary.json"),steps=sha(where/"decisions.json")))
            again=engine.sweep(db,p,limits=SearchLimits(checks_only=True),reader=reader)
            again.export(folder/"repeat")
            repeat=db.confirm(again)
            agreement=compare(result,again)
            audit=db.audit()
    finally:
        timer.stop.set()
        timer.sampler.join(4)
    require(all(sha(HOME/f)==h for f,h in version()["inventory"].items()),"Implementation changed")
    print(name,result.brief["decision"]["status"],seal(out/"submission.json",
             dict(decision=decision,repeated=repeat,again=again.times,scan=again.brief["observed"]["performance"],
             agreement=agreement,elapsed=time.monotonic()-start,peak_rss=timer.peak,confirmed=audit)),flush=True)


if __name__=="__main__":
    run(*sys.argv[1:])
