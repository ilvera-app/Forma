"""Score immutable project decisions on separate, preselected calls and exact original sources."""
from __future__ import annotations

import ast
from collections import Counter
import itertools
from pathlib import Path
import random
import sys
import time

from . import project_predict
from .project_predict import ROOT,REPORT,LIMITS,reveal
from .workshop import REPOS
from forma import lab,sweep
from forma.contracts import Collection,project_function
from forma.paths import read,sha,key,require,seal,save,canonical,digest,HOME

METHODS=(*LIMITS.methods,"unmodified")
TRIALS=("original","blind")


def inputs(name,trial):
    base=REPORT/name/trial
    folder=ROOT/"attempts"/name/trial/"submitted"
    envelope=read(base/"submission.json")
    policy=read(base/"protocol.json")
    stage="work"if trial=="blind"else"control"
    require(sha(base/"protocol.json")==envelope["policy"] and policy["framework"]==sha(project_predict.__file__)
            and sha(ROOT/stage/name/"inputs.json")==policy["scope"],"Mismatched policy")
    require(envelope["source"]==sha(folder/"summary.json") and envelope["steps"]==sha(folder/"decisions.json")
            and envelope["conditions"]==sha(folder/"timing.json"),"Changed selection")
    require(all(sha(folder/f)==v for f,v in envelope["version"]["artifacts"].items()),"Unbound artifact")
    s=read(folder/"summary.json")
    require(s["checkpoint"]==envelope["version"]["checkpoint"] and
            key(s["decision"])==envelope["version"]["decision"],"Different selection")
    return s,envelope,folder,policy


def commit():
    locks={}
    for name in REPOS:
        for t in TRIALS:
            s,a,p,policy=inputs(name,t)
            locks[name+"."+t]=dict(record=sha(REPORT/name/t/"submission.json"),
                          data=policy["scope"],program=policy["versions"]["local"],head=s["checkpoint"])
    require(len({v["program"]for v in locks.values()})==1,"Multiple mechanisms")
    return seal(REPORT/"commit.json",dict(programs=locks,reader=sha(__file__),methods=METHODS,
                         scope="two full cold snapshots, real and artificial discrepancies separated"))


def exact(body):
    return key(ast.dump(ast.parse(body),include_attributes=False))


def remeasure(sources,name,probes):
    """First guard against expensive calls. Count only known positive reference results."""
    if not probes:return [],{},dict(count=0,probes=0,disputed=0)
    codes=list(sources)
    screening,_=lab.execute(codes,name,probes,mode="limited",maximum=3500,size=8)
    valid=[i for i,row in enumerate(screening[0].results)if row["ran"]]
    if not valid:return [],{},dict(count=0,probes=len(probes),disputed=0)
    calls=[probes[i]for i in valid]
    # Verify the original without instrumentation, then use its exact values as the reference.
    (measured,),_=lab.execute([codes[0]],name,calls,mode="exact")
    actual=[]
    disputed=0
    for i,answer in enumerate(measured.results):
        if not answer["ran"]or not lab.equal(answer["value"],screening[0].results[valid[i]]["value"]):
            disputed+=1
            continue
        actual.append([calls[i],answer["value"]])
    scored={}
    if actual:
        # Run the altered base and each selected candidate under exactly the same bound.
        needed=[r for r,y in actual]
        required=[y for r,y in actual]
        scored[codes[0]]=dict(hits=len(actual),agrees=True,observed=len(actual),issue=None,
                   tag=key(measured.summary()))
        if len(codes)>1:
            checks,_=lab.execute(codes[1:],name,needed,mode="exact",size=5)
            for raw,batch in zip(codes[1:],checks,strict=True):
                flags=batch.flags(required)
                wrong=next((i for i in range(len(flags))if not flags[i]),None)
                issue=(dict(arguments=needed[wrong],expected=required[wrong],
                       response=batch.results[wrong]if wrong<len(batch.results)else None)if wrong is not None else None)
                scored[raw]=dict(hits=sum(flags),agrees=batch.matched(required),observed=len(batch.results),
                                  issue=issue,tag=key(batch.summary()))
    return actual,scored,dict(count=len(actual),probes=len(probes),disputed=disputed)


def grade(name):
    pin=commit()
    start=time.monotonic()
    p=REPORT/name
    hidden=ROOT/"withheld"/name/"faults.json"
    require(sha(hidden)==read(p/"preparation.json")["hidden"],"Fault inventory changed")
    withheld=read(hidden)
    source=reveal(ROOT/"control"/name)
    current=reveal(ROOT/"work"/name)
    require(source.revision==withheld["old"]and current.revision==withheld["current"],"Wrong original")
    clean,base,original_folder,_=inputs(name,"original")
    blind,archive,folder,_=inputs(name,"blind")
    require(source.revision==clean["source"]["revision"]and current.revision==blind["source"]["revision"],
            "Proposals not made on the fixed work tree")
    inventory=Collection(current)
    tasks=read(folder/"search.json")
    proposed={}
    details={}
    for m in LIMITS.methods:
        branch,records,omitted=sweep.consider(current,inventory,tasks,m,())
        if m=="full" and blind["decision"]["chosen"]:
            require(branch.revision==blind["decision"]["chosen"]["revision"]
                   and key(records)==key(blind["decision"]["chosen"]["edits"]),"Different combined outcome")
        proposed[m]=branch
        details[m]={r["subject"]:r for r in records}
    held={row["identity"] for row in withheld["results"]}
    observed={s["subject"] for s in blind["detected"]}
    natural={s["subject"] for s in clean["detected"]}
    direct={s["subject"] for s in blind["detected"] if s["selected"]}
    files={s["path"] for s in withheld["results"]}
    positions=[v["path"]for v in blind["attention"]]
    rnd=random.Random(77804)
    simple=rnd.sample(sorted(current.files),len(positions))
    base_order=[c.unit.path for c in inventory.contracts.values()]
    base_order=list(dict.fromkeys(base_order))[:len(positions)]
    # Ties in the ranking are resolved before opening the list of damaged subjects.
    top=list(dict.fromkeys(r["path"]for r in blind["detected"]))[:len(positions)]
    detection=dict(discoveries=len(observed),true=len(observed&held),selected=len(direct&held),
           undetected=sorted(held-observed),extra=sorted(observed-held),also_clean=sorted(observed&natural),
           width=len(positions),from_request=len(set(positions)&files),random_files=len(set(simple)&files),
           first_eligible=len(set(base_order)&files),prioritized_failures=len(set(top)&files))
    scores=[]
    for i,r in enumerate(withheld["results"]):
        address=r["identity"]
        location=r["path"]
        target=r["name"]
        before=project_function(source.source(location),location,target)
        damaged=inventory.contracts[address].unit
        require(before.identity==r["source"] and damaged.identity==r["damage"]
                and before.body==r["original"],"Changed subject")
        examples=inventory.contracts[address].examples
        public={key(q)for q,_ in examples}
        probes=r["independent"]
        require(not public.intersection(map(key,probes)),"Exposed test in future probes")
        items={m:project_function(proposed[m].source(location),location,target)
               for m in LIMITS.methods if address in details[m]}
        items["unmodified"]=damaged
        candidates=list(dict.fromkeys([before.source,damaged.source,*[v.source for v in items.values()]]))
        cases,journal,counts=remeasure(candidates,target,probes)
        controls={}
        for m,v in items.items():
            same=v.identity==before.identity
            structured=exact(v.body)==exact(before.body)
            actual=journal.get(v.source)
            controls[m]=dict(action=details.get(m,{}).get(address,{}).get("action"),output=v.identity,
                   original_text=same,original_ast=structured,
                   different_from_damaged=v.identity!=damaged.identity,
                   observed=actual,success=bool(len(cases)>=3 and actual and actual["agrees"]))
        scores.append(dict(subject=address,path=location,original=before.identity,target=target,
                   category=r["rule"],support=len(examples),exposed=r["revealed"],independent=counts,
                   changed=controls,cases=key(cases),actual_calls=cases))
        if i%10==0:print(name,i,round(time.monotonic()-start,1),flush=True)
    stats={}
    for m in METHODS:
        accepted=[i["changed"][m]for i in scores if m in i["changed"]]
        stats[m]=dict(answers=len(accepted),changed=sum(t["different_from_damaged"]for t in accepted),
            exact_body=sum(t["original_text"]for t in accepted),exact_ast=sum(t["original_ast"]for t in accepted),
            extra_matched=sum(t["success"]for t in accepted),extra_agreement=sum(t["observed"]["hits"]
                       for t in accepted if t["observed"]),
            wrong_on_observed=sum(bool(t["observed"] and not t["observed"]["agrees"])for t in accepted),
            rescues=sum(r["changed"].get(m,{}).get("success",False)and
                         not r["changed"]["unmodified"]["success"]for r in scores))
    duration=round(time.monotonic()-start,3)
    result=dict(study=pin,snapshot=name,n=len(scores),complete_probes=sum(r["independent"]["count"]>=3 for r in scores),
              probes=sum(r["independent"]["count"] for r in scores),detection=detection,stats=stats,
              combined=bool(blind["decision"]["chosen"]),problems=blind["decision"]["limitations"],
              issued_edits=len(blind["decision"]["chosen"]["edits"])if blind["decision"]["chosen"]else 0,
              failures_without_damage=clean["detected"],real_proposals=clean["decision"]["chosen"],
              original_scan=clean["observed"],scan=blind["observed"],repeated=archive["measurements"],
              time=archive["times"],grade_time=duration,results=scores,
              unilateral="only full method's joined, confirmed proposals are user-visible",
              scope="JSON-return equality on the observed probes, controls scored as prospective proposals only")
    save(p/"report.json",result)
    print(name,detection,stats,result["combined"],result["complete_probes"],flush=True)


if __name__=="__main__":
    if sys.argv[1]=="commit":print(commit())
    else:grade(sys.argv[1])
