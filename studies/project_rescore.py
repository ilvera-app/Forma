"""Repeated project measurement on the original untouched and perturbed cases."""
from __future__ import annotations

import ast
import sys
import time

from .project_predict import ROOT,REPORT,LIMITS,reveal
from .workshop import REPOS
from .project_grade import exact
from forma import lab,sweep
from forma.contracts import Collection,project_function
from forma.paths import read,key,digest,require,sha,seal,save,HOME,component_name


def retrieve(name,trial):
    base=REPORT/name/component_name(trial)
    folder=ROOT/"attempts"/name/trial/"submitted"
    envelope=read(base/"submission.json")
    prediction=read(base/"prediction.json")
    policy=read(base/"protocol.json")
    require(sha(base/"protocol.json")==prediction["policy"] and sha(base/"prediction.json")==envelope["decision"],
            "Mismatched policy")
    require(prediction["source"]==sha(folder/"summary.json") and prediction["steps"]==sha(folder/"decisions.json"),
            "Changed selection")
    require(all(sha(folder/f)==v for f,v in prediction["scope"]["artifacts"].items()),"Unbound artifact")
    s=read(folder/"summary.json")
    require(s["checkpoint"]==prediction["scope"]["checkpoint"] and
            key(s["decision"])==prediction["scope"]["decision"],"Different selection")
    return s,envelope,folder,policy


def commit(a,b,title):
    locks={}
    for name in REPOS:
        for t in (a,b):
            s,r,p,policy=retrieve(name,t)
            locks[name+"."+t]=dict(input=policy["scope"],record=sha(REPORT/name/t/"submission.json"),
                          program=policy["versions"]["local"],head=s["checkpoint"])
    require(len({v["program"]for v in locks.values()})==1,"Multiple mechanisms")
    return seal(REPORT/component_name(title)/"commit.json",dict(programs=locks,reader=sha(__file__),
                                   methods=list(LIMITS.methods),scope="repeated after seeing previous results"))


def grade(name,a,b,title):
    pin=commit(a,b,title)
    start=time.monotonic()
    p=REPORT/name
    hidden=ROOT/"withheld"/name/"faults.json"
    old=read(p/"report.json")
    index={r["subject"]:r for r in old["results"]}
    require(sha(hidden)==read(p/"preparation.json")["hidden"],"Fault inventory changed")
    withheld=read(hidden)
    source=reveal(ROOT/"control"/name)
    current=reveal(ROOT/"work"/name)
    require(source.revision==withheld["old"]and current.revision==withheld["current"],"Wrong original")
    clean,base,original_folder,_=retrieve(name,a)
    blind,archive,folder,_=retrieve(name,b)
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
    held=set(index)
    observed={s["subject"] for s in blind["detected"]}
    natural={s["subject"] for s in clean["detected"]}
    direct={s["subject"] for s in blind["detected"] if s["selected"]}
    detection=dict(discoveries=len(observed),true=len(observed&held),selected=len(direct&held),
           undetected=sorted(held-observed),extra=sorted(observed-held),also_clean=sorted(observed&natural))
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
        cases=index[address]["actual_calls"]
        require(key(cases)==index[address]["cases"] and not public&{key(x)for x,y in cases},
                "Changed or exposed comparison")
        items={m:project_function(proposed[m].source(location),location,target)
               for m in LIMITS.methods if address in details[m]}
        options=list(dict.fromkeys([before.source,*[v.source for v in items.values()]]))
        replies={}
        if cases:
            checked,cost=lab.execute(options,target,[x for x,y in cases],mode="exact",size=5)
            expected=[y for x,y in cases]
            require(checked[0].matched(expected),"Positive control changed")
            replies=dict(zip(options,checked,strict=True))
        controls={}
        for m,v in items.items():
            same=v.identity==before.identity
            structured=exact(v.body)==exact(before.body)
            actual=replies.get(v.source)
            controls[m]=dict(output=v.identity,original_text=same,original_ast=structured,
                   success=bool(len(cases)>=3 and actual and actual.matched(expected)),
                   observed=actual.summary() if actual else None)
        scores.append(dict(subject=address,path=location,original=before.identity,target=target,
                   category=r["rule"],support=len(examples),exposed=r["revealed"],independent=len(cases),
                   changed=controls,cases=key(cases)))
        if i%10==0:print(name,i,round(time.monotonic()-start,1),flush=True)
    stats={}
    for m in LIMITS.methods:
        accepted=[i["changed"][m]for i in scores if m in i["changed"]]
        stats[m]=dict(answers=len(accepted),
            exact_body=sum(t["original_text"]for t in accepted),exact_ast=sum(t["original_ast"]for t in accepted),
            extra_matched=sum(t["success"]for t in accepted),
            wins=sum(not index[i["subject"]]["changed"].get(m,{}).get("success") and
                     bool(i["changed"].get(m,{}).get("success"))for i in scores),
            losses=sum(not i["changed"].get(m,{}).get("success") and
                     bool(index[i["subject"]]["changed"].get(m,{}).get("success"))for i in scores))
    duration=round(time.monotonic()-start,3)
    result=dict(study=pin,snapshot=name,n=len(scores),original_grade=sha(p/"report.json"),
              probes=sum(r["independent"]for r in scores),detection=detection,stats=stats,
              combined=bool(blind["decision"]["chosen"]),problems=blind["decision"]["limitations"],
              issued_edits=len(blind["decision"]["chosen"]["edits"])if blind["decision"]["chosen"]else 0,
              failures_without_damage=clean["detected"],advisories=clean.get("advisories"),
              real_proposals=clean["decision"]["chosen"],original_scan=clean["observed"],
              scan=blind["observed"],repeated=archive["scan"],repeat_equality=archive["agreement"],
              time=read(folder/"timing.json"),grade_time=duration,results=scores,
              unilateral="only full method's joined, confirmed proposals are user-visible",
              scope="JSON-return equality on the observed probes, controls scored as prospective proposals only")
    save(REPORT/title/(name+".json"),result)
    print(name,detection,stats,result["combined"],flush=True)


if __name__=="__main__":
    if sys.argv[1]=="commit":print(commit(*sys.argv[2:]))
    else:grade(*sys.argv[1:])
