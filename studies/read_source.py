"""Read the project archive, inventory evidence, and separate calibration from blind work."""
from __future__ import annotations

from collections import Counter
import sys
import time

from .workshop import ROOT,REPORT,REPOS,project,files
from forma.contracts import Collection
from forma.survey import Readings
from forma.paths import read,key,digest,require,sha,seal,save,atomic,canonical


def calibration(name,path):
    return int(key([name,path])[:8],16)%5==0


def original(name):
    p=read(ROOT/(name+".json"))
    original=project(name,p["tree"])
    require(p["scope"]["revision"]==original.revision,"Source changed")
    return original


def scan(name,split,tag):
    desk=ROOT/split/name/tag
    start=time.perf_counter()
    task=Collection(original(name))
    workload={j for j,job in task.contracts.items()
              if (split=="calibration")==calibration(name,job.unit.path)}
    readout=Readings()
    print(name,len(workload),'subjects',len(task.contracts),'total',flush=True)
    tested=readout.scan(task,select=workload,notify=lambda n,t:print(n,t,flush=True))
    t=round(time.perf_counter()-start,3)
    print(tested.summary(),flush=True)
    records={j:dict(claim=task.contracts[j].describe(),result=z)
             for j,z in tested.records.items()}
    if split=="calibration":
        for v in [q for q in records.values() if q["result"]["state"]!="agree"][:8]:
            s,r=v["claim"]["signature"],v["result"]
            print(s["path"],s["name"],r["state"],str(r["example"])[:190])
    data=seal(desk/"measured.json",records)
    save(desk/"summary.json",dict(scan=tested.summary(),scope=task.describe(),cohort=split,results=data,seconds=t))


if __name__=="__main__":
    scan(*sys.argv[1:])
