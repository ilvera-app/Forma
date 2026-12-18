"""Grade only submitted programs, after sealing all decisions and held evidence."""
from __future__ import annotations

import ast
import itertools
from collections import Counter
import statistics
import time
import sys
import zipfile
import numpy as np

from .repair_inputs import ROOT,REPORT,ARCHIVE,RELEASE,content
from .repair_submit import pins,STRATEGIES
from forma import lab
from forma.repair import approved,perturb
from forma.paths import read,key,digest,require,sha,seal,save,atomic,canonical

EXTRA=24
MINIMUM=5


def compare_ast(a,b,name):
    def semantic(code):
        tree=ast.parse(code)
        for node in ast.walk(tree):
            if isinstance(node,(ast.Module,ast.FunctionDef)):
                node.body=[v for v in node.body if not (isinstance(v,ast.Expr)and isinstance(v.value,ast.Constant)
                             and type(v.value.value)is str)]
        return ast.dump(tree)
    return semantic(a)==semantic(b)


def challenge(program,name,published):
    # Avoid hanging on uncontracted inputs. Accept only remeasured, identical, exact reference outputs.
    calls=list(perturb(published,limit=EXTRA))
    if not calls:return [],dict(reason="No distinct mutations")
    (measured,),info=lab.execute([program],name,calls,mode="limited",maximum=2000)
    good=[(row,v["value"])for row,v in zip(calls,measured.results)if v["ran"]]
    if not good:return [],dict(requested=len(calls),limited=measured.summary(),reason="No compatible outputs")
    (confirmed,),_=lab.execute([program],name,[x for x,y in good],mode="exact")
    selected=[(x,y)for (x,y),z in zip(good,confirmed.results)if z["ran"]and lab.equal(z["value"],y)]
    return selected,dict(requested=len(calls),limited=measured.summary(),exact=confirmed.summary(),
                         admitted=len(selected))


def exact_replies(programs,name,rows):
    """Retry a resource failure on an individual candidate. Never discard an unavailable submission."""
    replies,_=lab.execute(programs,name,rows,mode="exact",size=5)
    if len(replies)>1:
        for i,r in enumerate(replies):
            if not r.results:
                (replies[i],),_=lab.execute([programs[i]],name,rows,mode="exact")
    return replies


def judge_one(t,pred,held,z):
    name=t["name"]
    rid=t["id"]
    keyfile=ROOT/"grade"/(str(rid)+".json")
    methods={}
    for method in STRATEGIES:
        choice=pred["methods"].get(method,{})
        methods[method]=dict(offered=choice.get("offered",0),attempts=choice.get("probed",0),
             submitted=bool(choice.get("decided")),matched=False,strict=False,same_tree=False,
             more=False,pick=choice.get("proposal"),all_public_solutions=choice.get("passes",0))
    record=dict(id=rid,file=t["path"],status=pred["status"],original=pred["source"],methods=methods,
                public=len(t["rows"]),held=len(held["rows"]),runtime=pred["elapsed"].get("total"),
                measurements=0,reference_known=False)
    if pred["summary"]:
        prior=pred["summary"]["baseline"]
        record.update(reason=prior["reason"],baseline_hit=prior["reason"]=="Original passed all available calls",
                      compiled=pred["summary"]["cost"]["materialized"],
                      touched=pred["summary"]["cost"]["attempted"],
                      unsupported=pred["summary"]["cost"]["unknown"],
                      explicit_limit=prior["timing_fault"])
    else:record.update(reason=pred.get("reason"))
    full=t["rows"]+held["rows"]
    ref=content(z,held["path"]).decode()
    data=dict(id=rid,expected=full,reference=approved(ref),grade={},script=sha(__file__))
    rows=[a for a,y in full]
    wanted=[v for a,v in full]
    require(len({key(a)for a in rows})==len(rows),"Duplicate published input")
    results={}
    proposals=pred["proposals"]
    if proposals:
        replies=exact_replies(list(proposals.values()),name,rows)
        for (tag,program),reply in zip(proposals.items(),replies,strict=True):
            flags=reply.flags(wanted)
            results[tag]=dict(matched=reply.matched(wanted),same_tree=compare_ast(program,ref,name),
                correct=sum(flags),extra_equal=False,refuted=not all(flags),available=bool(reply.results))
            data["grade"][tag]=dict(published=reply.summary(),flags=flags)
            require(reply.source==approved(program),"Changed submitted version")
    try:
        # Positive control and independent ground truth.
        (correct,)=exact_replies([ref],name,rows)
        data["control"]=correct.summary()
        record["reference_known"]=correct.matched(wanted)
        record["anchor_score"]=sum(correct.flags(wanted))
        if proposals:
            more,audit=challenge(ref,name,rows)
            data["extra"]=more
            data["oracle"]=audit
            require(not {key(a)for a,y in more}&{key(a)for a in rows},"Repeated observation")
            record["measurements"]=len(more)
            if more:
                replies=exact_replies(list(proposals.values()),name,[x for x,y in more])
                for tag,reply in zip(proposals,replies,strict=True):
                    y=[q for _,q in more]
                    flags=reply.flags(y)
                    results[tag].update(extra_equal=reply.matched(y),extra_correct=sum(flags),
                                        extra_n=len(y),extra_ran=bool(reply.results))
                    data["grade"][tag].update(extra=reply.summary(),extra_flags=flags)
    except ValueError as err:
        record["ineligible"]=str(err)[:160]
    for k,item in methods.items():
        uid=item["pick"]
        if not uid:continue
        choice=pred["methods"][k]
        require(choice["exact"]==approved(proposals[uid])and uid in choice["verified"],"Unbound outcome")
        r=results[uid]
        additional=bool(r["extra_equal"]and record["measurements"]>=MINIMUM)
        item.update(matched=r["matched"],same_tree=r["same_tree"],correct=r["correct"],ran=r["available"],
                    more=additional,strict=bool(r["matched"]and additional and record["reference_known"]),
                    later_equal=r.get("extra_correct"),later_ran=r.get("extra_ran"))
    atomic(keyfile,canonical(data))
    return dict(record,evidence=sha(keyfile))


def submit():
    envelope=read(REPORT/"committed.json")
    require(envelope["profile"]==sha(REPORT/"method.json") and read(REPORT/"method.json")==pins(),
            "Changed repair policy during comparison")
    graded=seal(REPORT/"assessment.json",dict(code=sha(__file__),submitted=sha(REPORT/"committed.json"),
                                                extra=EXTRA,minimum=MINIMUM))
    inventory=read(REPORT/"inventory.json")
    require(inventory["visible"]==sha(ROOT/"public.json")and len(envelope["files"])==31 and
            inventory["separate"]==sha(ROOT/"separate"/"judge.json")and sha(RELEASE)==ARCHIVE,
            "Incomplete tasks")
    src=read(ROOT/"public.json")
    hidden=read(ROOT/"separate"/"judge.json")
    combined=[]
    then=time.perf_counter()
    with zipfile.ZipFile(RELEASE)as z:
        for i,(t,h,claim) in enumerate(zip(src,hidden,envelope["files"],strict=True)):
            file=ROOT/"predicted"/(str(t["id"])+".json")
            require(claim["id"]==t["id"]==h["id"]and sha(file)==claim["pin"],"Different forecast")
            current=ROOT/"grade"/(str(t["id"])+"-summary.json")
            check=ROOT/"grade"/(str(t["id"])+".json")
            if not current.exists():
                outcome=judge_one(t,read(file),h,z)
                atomic(current,canonical(dict(outcome,graded=graded)))
            item=read(current)
            require(item["graded"]==graded and item["evidence"]==sha(check),"Grade was altered")
            combined.append(item)
            if i%4==0:print("judged",i+1,round(time.perf_counter()-then,1),flush=True)
    summary={}
    for method in STRATEGIES:
        selected=[row["methods"][method]for row in combined]
        summary[method]={k:sum(item[k]for item in selected)for k in
                          ("submitted","matched","strict","same_tree","attempts","more")}
        print(method,summary[method],flush=True)
    ms=[r["runtime"]for r in combined if r["runtime"]is not None]
    save(REPORT/"results.json",dict(summary=summary,details=combined,version=graded,all_algorithms=40,
         original_pass=sum(r.get("baseline_hit",False)for r in combined), json_interfaces=len(combined),
         public=sum(r["public"]for r in combined),separate=sum(r["held"]for r in combined),
         available=sum(r["reference_known"]for r in combined),extra=sum(r["measurements"]for r in combined),
         timing_ms=dict(median=float(np.median(ms)),p95=float(np.percentile(ms,95)),total=sum(ms)),
         scope="Data-compatible JSON cases. Local exercise, exact comparison, separate generated challenge."))


if __name__=="__main__":
    submit()
