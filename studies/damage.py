"""Proposal-blind controlled corruption. No original location or answer list in the work tree."""
from __future__ import annotations

import ast
import base64
from collections import Counter
import itertools
from pathlib import Path
import random
import sys
import time
import zlib

from .workshop import ROOT,REPORT,REPOS,project,files
from .read_source import original,calibration
from forma import lab,amend,contracts
from forma.paths import read,key,digest,require,sha,seal,save,atomic,canonical
from forma.contracts import project_function,Collection
from forma.project import Project
from forma.repair import perturb
from forma.survey import observer

RESERVED=ROOT/"withheld"
VIEW=ROOT/"work"


def policy():
    return dict(generator=sha(__file__),runtime=observer(),bank=sha(amend.__file__),
                study=sha(Path(__file__).with_name("WORKSHOP.md")),
                schedule=sha(Path(__file__).with_name("WORKSHOP_POLICY.md")))


def bundle(project):
    raw=canonical({p:base64.b64encode(f.body.encode()).decode("ascii")for p,f in project.files.items()})
    return zlib.compress(raw,1)


def pack(project,where):
    data=bundle(project)
    if not where.is_file():
        atomic(where,data)
    require(where.read_bytes()==data,"Preserve earlier work tree")
    return digest(data)


def candidates(name,collection,old):
    order=sorted(collection.contracts.items(), key=lambda pair:key([name,pair[0],"mutation draw"]))
    paths=set()
    shapes=set()
    for ident,job in order:
        unit=job.unit
        if calibration(name,unit.path) or len(job.examples)<3 or unit.path in paths:continue
        row=old[ident]
        require(row["claim"]["claim"]==job.claim,"Evidence mismatch")
        if row["result"]["state"]!="agree":continue
        try:
            prog=amend.Program(unit.source,unit.name)
            edits=[a for a in prog.enumerate() if a.rule in ("operator","constant")and unit.permits(a)]
        except contracts.EXCEPTIONS:continue
        shape=key([type(v).__name__ for v in prog.nodes])
        if shape in shapes or not edits:continue
        random.Random(int(key([ident,unit.identity,"sequence"])[:12],16)).shuffle(edits)
        shapes.add(shape)
        paths.add(unit.path)
        yield ident,job,edits[:24]
        if len(paths)>=60:break


def prepare(name):
    stamp=time.perf_counter()
    base=original(name)
    tasks=Collection(base)
    before=ROOT/"sealed"/name/"clean"
    raw=read(before/"measured.json")
    require(sha(before/"measured.json")==read(before/"summary.json")["results"],"Different originals")
    all_counters=Counter()
    outcomes=[]
    rejected=[]
    for ident,job,edits in candidates(name,tasks,raw):
        all_counters["eligible_files"]+=1
        all_counters["trials"]+=len(edits)
        unit=job.unit
        text=base.source(unit.path)
        calls=[x for x,y in job.examples]
        target=[y for x,y in job.examples]
        options=[]
        for a in edits:
            try:
                changed,action=unit.replace(text,a)
                code=project_function(changed,unit.path,unit.name)
                require(a.apply(unit.source)==code.source,"Changed scope")
                options.append((changed,action,code,a.rule))
            except contracts.EXCEPTIONS:
                all_counters["invalid_changes"]+=1
        if not options:
            rejected.append(dict(id=ident,reason="no valid edit"))
            continue
        screened,spent=lab.execute([s.source for _,_,s,_ in options],unit.name,calls,
                                   mode="limited",maximum=4000,size=16)
        all_counters["limited_fuel"]+=spent["fuel"]
        witness=None
        for trial,((changed,action,proposal,rule),quick)in enumerate(zip(options,screened,strict=True)):
            if not quick.results or quick.matched(target):continue
            if not any(r["ran"] and not lab.equal(r["value"],y) for r,y in zip(quick.results,target)):
                continue
            (actual,),a=lab.execute([proposal.source],unit.name,calls,mode="exact")
            all_counters["exact_fuel"]+=a["fuel"]
            if not actual.results:continue
            disagreements=[i for i,(r,y) in enumerate(zip(actual.results,target))if
                           r["ran"] and not lab.equal(r["value"],y)]
            if not disagreements:continue
            # The positive control is measured independently of other proposals.
            (control,),b=lab.execute([unit.source],unit.name,calls,mode="exact")
            all_counters["exact_fuel"]+=b["fuel"]
            if not control.matched(target):
                all_counters["failed_controls"]+=1
                break
            probes=list(perturb(calls,limit=28))
            require(not set(map(key,calls))&set(map(key,probes)),"Exposed test in future probes")
            witness=dict(identity=ident,path=unit.path,name=unit.name,subject=job.claim,rule=rule,
                         variation=trial,trial=action,source=unit.identity,damage=proposal.identity,
                         original=unit.body,actual=actual.summary(),positive=control.summary(),
                         independent=probes,revealed=disagreements,change=changed)
            break
        if not witness:
            rejected.append(dict(id=ident,reason="no witnessed different result"))
            continue
        outcomes.append(witness)
        if len(outcomes)%5==0:print(name,len(outcomes),all_counters["eligible_files"],
                       round(time.perf_counter()-stamp,1),flush=True)
        if len(outcomes)==40:break
    patches=[(o["path"],o["trial"]["before"],o.pop("change"))for o in outcomes]
    altered=base.imagine(base.revision,patches)
    require(len(patches)==len(set(path for path,_,_ in patches)),"Overlapping changes")
    collection=Collection(altered)
    for o in outcomes:
        job=collection.contracts[o["identity"]]
        require(job.unit.identity==o["damage"] and job.examples==tasks.contracts[o["identity"]].examples,
                "Modified support")
    accepted=seal(RESERVED/name/"faults.json",dict(old=base.revision,current=altered.revision,
             profile=policy(),results=outcomes,rejected=rejected))
    print(name,len(outcomes),all_counters,flush=True)
    view=pack(altered,VIEW/name/"tasks.pack")
    # The damaged work tree contains every visible file and no original identifiers.
    seal(VIEW/name/"inputs.json",dict(name=name,commit=altered.revision,data=view,
         contract="Find and repair disagreements with existing examples. Preserve all tests and documentation."))
    save(REPORT/name/"preparation.json",dict(version=policy(),hidden=accepted,
                    files=len(base.files),tasks=len(outcomes),counts=dict(all_counters),inputs=view,
                    seconds=time.perf_counter()-stamp))


if __name__=="__main__":
    prepare(sys.argv[1])
