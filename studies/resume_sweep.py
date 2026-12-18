"""Recover a completed project experiment without re-running or changing its decisions.

The first harness wrongly compared 'selected' in repair and report-only tasks.
Hold the original code and measurements. Check every other field, including
order and every individual result, then verify both selection policies.
"""
from __future__ import annotations

import json
from pathlib import Path
import sys
import time

from . import project_predict
from .project_predict import REPORT,ROOT,LIMITS
from forma.engine import Outcome
from forma.history import History,version
from forma.life import episode
from forma.paths import HOME,component_name,read,sha,key,require,seal,save,atomic


def observations(log):
    return {i:dict(status=r["state"],claim=r["claim"],source=r["source"],wrong=r["disagreements"],
                 errors=r["errors"],witness=r["example"],request=r["requested"],
                 correct=r["correct"],results=r["reading"]["observed"] if r["reading"]else None)
            for i,r in log["observations"].items()}


def check_order(rows,record,view):
    scores={r["path"]:j for j,r in enumerate(record["focus"][0]["attention"])}
    by_id={r["subject"]:r for r in rows}
    def priority(i):
        x=view["observations"][i]
        return (-int(x["state"]=="different"),-len(x["disagreements"]),-x["observed"],
                scores.get(by_id[i]["path"],99),i)
    require(len(by_id)==len(rows)and list(by_id)==sorted(by_id,key=priority),
            "The order cannot be explained by that request's focus")


def same_findings(first,second):
    require(len(first)==len(second),"A discrepancy disappeared")
    revised=set()
    by_id={r["subject"]:r for r in second}
    for a in first:
        b=by_id[a["subject"]]
        require({**a,"selected":False}==b,"The measured failure changed")
        if a["selected"]!=b["selected"]:
            require(a["selected"] is True and b["selected"]is False, "Unknown selection semantics")
            revised.add(a["subject"])
    return revised


def restore(name,trial):
    base=ROOT/"attempts"/component_name(name)/component_name(trial)
    results=REPORT/name/trial
    folder=base/"submitted"
    require((base/"operations.sqlite").is_file()and (folder/"summary.json").is_file(),"No recorded result")
    protocol=read(results/"protocol.json")
    require(version()==protocol["versions"] and sha(project_predict.__file__)==protocol["framework"],
            "A different study is installed")
    original=read(folder/"summary.json")
    decision=Outcome(original,read(folder/"decisions.json"),
             {f:(folder/f).read_bytes() for f in original["artifacts"]},read(folder/"timing.json"))
    with History(base/"operations.sqlite")as db:
        state,second=episode(db)
        first,recorded=episode(db,original["checkpoint"])
        require(state["before"]==original["checkpoint"] and state["revision"]==first["revision"]
                and state["hard"]["operation"]=="inspect" and first["hard"]["operation"]=="repair",
                "The two episodes are different projects")
        require(first["revision_of_engine"]==state["revision_of_engine"]==version()["local"]
                and key(first["hard"])==key({**state["hard"],"operation":"repair"}),"Changed authority or model")
        require(key(recorded["focus"][0]["subjects"])==key(original["detected"]),"Changed findings")
        bound=db.confirm(decision)
        all_events=db.audit()
        a=original["detected"]
        b=second["focus"][0]["subjects"]
        selected=same_findings(a,b)
        require(selected and selected==set(recorded["imagine"][0]["subjects"])
                and not second["imagine"][0]["subjects"],"Unexpected repair selection")
        first_view=read(folder/"inspection.json")
        pins=second["finish"][0]["artifacts"]
        last_view=json.loads(db.read_blob(pins["inspection.json"]))
        require(first_view["protocols"]==last_view["protocols"] and first_view["inventory"]==last_view["inventory"],
                "Different evidence owners")
        firsts=observations(first_view)
        require(firsts==observations(last_view),"Observed behavior changed during repeat")
        check_order(a,recorded,first_view)
        check_order(b,second,last_view)
        order=[i for i,(l,r) in enumerate(zip(a,b,strict=True)) if l["subject"]!=r["subject"]]
        require(recorded["observe"][0]["evidence"]["digest"]==original["observed"]["digest"],
                "The response belongs to a different source")
        # No decisions are recomputed. Reopen only existing, committed items.
        report=dict(policy=sha(results/"protocol.json"),version=bound,confirmation=all_events,close=all_events,
            repeat=None,estimated_peak_process_tree_rss=None,load=None,through_decision=None,
            measurements=second["observe"][0]["evidence"]["performance"],times=decision.times,
            total=None,source=sha(folder/"summary.json"),steps=sha(folder/"decisions.json"),
            conditions=sha(folder/"timing.json"),recovery=dict(script=sha(__file__),same=key(firsts),
              distinct_decisions=len(selected),repeat=pins,all_results=len(firsts),
              changed_positions=order,ordering="Reconstructed separately for the original repair and report-only wording",
              reason="The original assertion incorrectly required report-only mode to select repairs.",
              unavailable="Wall time around the process and peak memory were not stored before the assertion."))
        print(name,trial,len(selected),len(firsts),seal(results/"submission.json",report))


if __name__=="__main__":
    restore(*sys.argv[1:])
