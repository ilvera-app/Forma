"""A proposal worker. Receives a single project, no file list of modifications or teacher answers."""
from __future__ import annotations

import base64
import json
from pathlib import Path
import psutil
import sys
import time
import threading
import zlib

from forma.engine import Engineer
from forma.history import History,version
from forma.paths import HOME,STATE,seal,sha,read,save,key,digest,require,component_name
from forma.project import Project
from forma.sweep import REQUEST,SearchLimits
from forma.survey import Readings

ROOT=STATE/"workshop"
REPORT=HOME/"results"/"workshop"
LIMITS=SearchLimits(64,64,3,False,("full","structural","random","structural_trace","learned_trace"))


def reveal(folder):
    spec=read(folder/"inputs.json")
    data=(folder/"tasks.pack").read_bytes()
    require(digest(data)==spec["data"] and spec["contract"]==REQUEST,"Incorrect snapshot")
    p=Project.from_text(spec["name"],{k:base64.b64decode(v) for k,v in json.loads(zlib.decompress(data)).items()})
    require(p.revision==spec["commit"],"Different project bytes")
    return p


class Monitor:
    def __init__(self):
        self.pid=psutil.Process()
        self.stop=threading.Event()
        self.peak=0
        self.sampler=threading.Thread(target=self.measure,daemon=True)

    def measure(self):
        while not self.stop.is_set():
            try:
                procs=[self.pid,*self.pid.children(recursive=True)]
                self.peak=max(self.peak,sum(p.memory_info().rss for p in procs))
            except psutil.Error:pass
            self.stop.wait(.5)


def decide(name,batch,trial):
    task=ROOT/component_name(batch)/component_name(name)
    results=REPORT/name/component_name(trial)
    folder=ROOT/"attempts"/name/trial
    policy=seal(results/"protocol.json",dict(framework=sha(__file__),scope=sha(task/"inputs.json"),
        versions=version(),limits=LIMITS.__dict__,rules=[sha(Path(__file__).with_name(k))
           for k in ("WORKSHOP.md","WORKSHOP_POLICY.md")]))
    start=time.monotonic()
    metric=Monitor()
    metric.sampler.start()
    p=reveal(task)
    after=time.monotonic()
    engine=Engineer()
    reader=Readings()
    with History(folder/"operations.sqlite")as db:
        require(db.current is None,"A study must start from a fresh history")
        def update(mark,duration):print(name,mark,round(duration/1000.,3),flush=True)
        r=engine.sweep(db,p,limits=LIMITS,reader=reader,notify=update)
        view=db.confirm(r)
        elapsed=time.monotonic()-start
        dest=r.export(folder/"submitted")
        checked=db.audit()
        # Only ask for a remeasurement of the unchanged tree. No update or new proposal is allowed.
        follow=engine.sweep(db,p,limits=SearchLimits(checks_only=True),reader=reader)
        require(key(follow.brief["detected"])==key(r.brief["detected"]),"Cached scan changed a decision")
        follow.export(folder/"repeat")
        close=db.audit()
    metric.stop.set()
    metric.sampler.join(4)
    require(sha(results/"protocol.json")==policy and all(sha(HOME/f)==h for f,h in version()["inventory"].items()),
            "Changed measurement environment")
    summary=dict(policy=policy,version=view,confirmation=checked,close=close,repeat=follow.times,
                 estimated_peak_process_tree_rss=metric.peak,load=after-start,through_decision=elapsed,
                 measurements=follow.brief["observed"]["performance"],times=r.times,
                 total=time.monotonic()-start,source=sha(dest/"summary.json"),
                 steps=sha(dest/"decisions.json"),conditions=sha(dest/"timing.json"))
    print(name,len(r.brief["detected"]),r.brief["decision"]["status"],
          seal(results/"submission.json",summary),flush=True)


if __name__=="__main__":
    decide(*sys.argv[1:])
