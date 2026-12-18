"""Recover prior measured successes only at the identical executable boundary.

A history carries a pointer to a report, never a new signing authority.
Look up the original evidence again when any detail of its owner changes.
"""
from __future__ import annotations

import json
import time

from . import lab,targets
from .history import CURRENT,EVENT
from .paths import canonical,digest,key,require,sha,HUMAN


def platform():
    """Fingerprint the actual guest libraries and runtime, including local bindings."""
    import sys
    from pathlib import Path
    root=targets.INTERPRETER
    module=Path(targets.runtime().__file__).resolve().parent
    actual=sha(root/"python.wasm")
    require(actual==targets.INTERPRETER_SHA,"The guest changed")
    files={}
    for name,parent in [("interpreter",root/"lib"),("environment",module)]:
        for location in sorted(parent.rglob("*")):
            if not location.is_file():continue
            if name=="environment" and location.suffix in (".pyc",".pyo"):continue
            files[name+"/"+location.relative_to(parent).as_posix()]=sha(location)
    require(any(k.startswith("interpreter/")for k in files),"Missing guest library")
    return key([actual,files,sys.version,sha(__file__)])


def location(history,scope,reader,artifact):
    event=history.get(EVENT)
    state=history.get(CURRENT)
    require(event["phase"]=="render" and event["payload"]["outputs"]["inspection.json"]==artifact
             and artifact in event["assets"],"An inspection needs an observed report")
    return dict(person=scope,authority=None,reader=reader.tool,version=state["revision"],asset=artifact,
                episode=event["episode"],when=history.tip,project=key(state["project"]))


def verified(record,job):
    """Check a complete success against every current call and its exact expected value."""
    if record.get("state")!="agree":return False
    if record.get("claim")!=job.claim or record.get("source")!=job.unit.identity:return False
    inputs=key([a for a,y in job.examples])
    reply=record["reading"]
    origin=reply["producer"]
    answers=reply["observed"]
    outcome=bool(len(job.examples))and len(answers)==len(job.examples)and all(
            t["ran"] is True and t["error"]is None and lab.equal(t["value"],expected)
            for t,(_,expected)in zip(answers,job.examples))
    require(record["subject"]==job.address and reply["input"]==origin["inputs"]==inputs and
            reply["target"]==job.unit.name==origin["target"]and
            record["source"]==reply["source"]==origin["executed"]and origin["state"]=="ran"and
            origin["mode"]in ("group","exact") and origin["interpreter"]==targets.INTERPRETER_SHA
            and record["observed"]==record["correct"]==record["requested"]==len(job.examples)
            and not record["errors"]and not record["disagreements"] and outcome,
            "Incomplete or contradictory saved answer")
    return True


def from_history(history,scope,reader,inventory,*,fresh=False):
    """Reconstruct only successes on the unmodified source from the current lineage."""
    # A caller may retain the reader while changing histories or rolling back.
    # Only observations reachable from this exact branch can seed a new sweep.
    reader.seen.clear()
    start=time.perf_counter()
    project=inventory.project
    marker=history.recall(project.name,"measurements")
    def state(reason,restored=0):
        return dict(previous=marker["when"]if marker and marker["person"]==scope else None,
                    restored=restored,reason=reason,ms=round(1000*(time.perf_counter()-start),3))
    if fresh:return state("explicit fresh inspection")
    if not marker:return state("no prior observation")
    if marker["person"]!=scope:return state("different audience")
    if marker["reader"]!=reader.tool:return state("different observer")
    coordinate=marker["when"]
    require(marker["project"]==key(project.name)and marker["authority"]is None and history.present(coordinate),
            "Detached inspection reference")
    event=history.get(EVENT,at=coordinate)
    source=history.get(CURRENT,at=coordinate)
    anchor=source["hard"]
    proof=marker["asset"]
    require(event["phase"]=="render"==source["phase"]and anchor["reader"]==reader.tool and
            marker["version"]==event["source"]==source["revision"]and
            key(anchor)==source["contract"]and event["episode"]==marker["episode"]==source["episode"] and
            source["project"]==project.name and anchor["scope"]==scope and proof in event["assets"]and
            event["payload"]["outputs"]["inspection.json"]==proof,"Unexpected inspection identity")
    raw=history.read_blob(proof)
    require(digest(raw)==proof,"Report fingerprint mismatch")
    data=json.loads(raw)
    where=data["inventory"]["project"]
    require(where["revision"]==marker["version"]and where["project"]==project.name and
           set(data["observations"])==set(data["protocols"]),"Missing earlier measurement")
    # Identity requires the same source, helper closure, binding and example owner.
    # An unconfirmed proposal in confirmation.json is never a source here.
    eligible={}
    for address,job in inventory.contracts.items():
        before=data["observations"].get(address)
        if not before or before.get("claim")!=job.claim:continue
        require(key(data["protocols"][address])==key(job.describe()),"Incorrect prior observation owner")
        if not verified(before,job):continue
        index=key([project.name,job.claim,reader.tool])
        payload=canonical(before)
        eligible[index]=(payload,digest(payload))
    reader.seen.update(eligible)
    return state("restored original measurements",len(eligible))
