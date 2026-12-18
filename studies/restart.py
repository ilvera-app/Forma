"""Measure cross-process observation reuse and compare every result after changes."""
from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
import time
import tempfile

from .project_predict import ROOT,reveal
from .resume_sweep import observations
from forma import restart
from forma.engine import Engineer
from forma.history import History,version,CURRENT,EVENT
from forma.paths import read,key,digest,require,sha,seal,save,canonical,HOME,MODELS,STATE,component_name
from forma.sweep import SearchLimits
from forma.project import Project

O=HOME/"results"/"restart"
CACHE=STATE/"restart"
SCHEDULE=("initial","reopen","extra","dirty","fresh","again")
PLAN=Path(__file__).with_name("RESTART.md")


def execute(name,which,label):
    require(name in ("algorithms","keon")and which in SCHEDULE,"Unregistered observation")
    p=reveal(ROOT/("control"if which in ("initial","reopen","extra")else "work")/name)
    if which=="extra":
        p=p.imagine(p.revision,[("workshop_notes.md",None,"Unrelated file\n")])
    folder=CACHE/label/name
    store=folder/"history.sqlite"
    require(store.exists()==(which!="initial"),"Unexpected history")
    with History.workspace(store,separate=True)as db:
        result=Engineer().sweep(db,p,limits=SearchLimits(parallel=1,checks_only=True,fresh=(which=="fresh")))
        db.confirm(result)
        inspection=json.loads(result.files["inspection.json"])
        table=observations(inspection)
        mark=seal(folder/(which+".json"),table)
        receipt=db.audit()
    record=dict(observed=result.brief["observed"],reload=result.brief["history"],timing=result.times,
                version=version()["local"],summary=result.brief["source"],reference=mark,head=receipt["head"],
                audit=receipt["depth"],size=store.stat().st_size)
    save(folder/(which+".report.json"),record)
    print(which,record["timing"]["total"],record["reload"]["restored"],receipt["depth"],flush=True)


def run(name,label):
    label=component_name(label)
    r=O/label/name
    start=time.monotonic()
    contract=seal(r/"plan.json",dict(script=sha(__file__),procedure=sha(PLAN),engine=version()["local"],
          prior=[sha(ROOT/t/name/"inputs.json")for t in ("control","work")],schedule=SCHEDULE))
    rows={}
    def ledger(when):return read(CACHE/label/name/(when+".json"))
    for which in SCHEDULE:
        now=time.monotonic()
        result=subprocess.run([sys.executable,"-B","-u","-m","studies.restart","process",name,label,which],
                         cwd=HOME,timeout=720,check=True)
        elapsed=time.monotonic()-now
        rows[which]=t=read(CACHE/label/name/(which+".report.json"))
        t["complete_seconds"]=round(elapsed,4)
        require(t["version"]==version()["local"]and t["reference"]==key(ledger(which)),"Changed observation")
    clean,changed=ledger("initial"),ledger("fresh")
    for mode in ("reopen","extra"):
        require(key(clean)==rows[mode]["reference"],"Clean source results diverged")
    for mode in ("dirty","again"):
        require(key(changed)==rows[mode]["reference"],"Changed source results diverged")
    counts={}
    for mode in ("reopen","extra","dirty","fresh","again"):
        earlier=clean if mode in ("reopen","extra","dirty")else changed
        now=ledger(mode)
        possible={i for i,v in now.items()if i in earlier and earlier[i]["status"]=="agree"and
                   earlier[i]["claim"]==v["claim"]and v["source"]==earlier[i]["source"]}
        aliases=rows[mode]["observed"]["performance"].get("reused",0)
        require(aliases==(0 if mode=="fresh"else len(possible))==rows[mode]["reload"]["restored"],
                "Unexpected observation reuse")
        counts[mode]=dict(same=len(possible),reused=aliases,rerun=len(now)-aliases,
                           seconds=rows[mode]["complete_seconds"])
    print(name,rows["initial"]["complete_seconds"],counts,flush=True)
    seal(r/"results.json",dict(rows=rows,manifest=contract,reuse=counts,wall=time.monotonic()-start,
        equal=dict(unchanged=True,changed=True),scope="previously measured, isolated source projections"))


if __name__=="__main__":
    if sys.argv[1]=="run":run(*sys.argv[2:])
    if sys.argv[1]=="process":execute(sys.argv[2],sys.argv[4],component_name(sys.argv[3]))
