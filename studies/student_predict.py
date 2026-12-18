"""Measure revisions on anonymous, independently authored functions.

The public interface knows a procedure and literal input/output observations.
No label about the location of a bug or the content of a correction is available.
"""
from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
import sys
import time

from forma import lab,repair,change,distribution,intervention,amend,natural,schema,targets
from forma.joint import Joint
from forma.perception import Population
from forma.paths import read,key,digest,require,sha,seal,canonical,HOME,MODELS

from .classroom import DEST,FOLDER,examples,STUDY,UNITS

RULES=Path(__file__).with_name("STUDENT_POLICY.md")
POLICIES=("full","changes_trace","former_trace","changes","simple_trace","structural_trace",
          "structural","random","uniform","learned_trace")
CAP=64
PRIMARY="changes_trace"
UNKNOWN={"NameError","ImportError","ModuleNotFoundError","MemoryError","RecursionError","NotImplementedError","_Over"}
EXCEPTIONS=(UnicodeError,TypeError,SyntaxError,KeyError,IndexError,ValueError,RecursionError,
            AttributeError,OverflowError,ZeroDivisionError)


def controls(mind,panel):
    files=(lab,repair,change,distribution,intervention,amend,natural,schema,targets)
    return dict(source=sha(__file__),runtime={v.__name__:sha(v.__file__)for v in files},
             conditions=[sha(STUDY),sha(RULES)],ordering=POLICIES,learned=intervention.identity(),
             brief=sha(DEST/"register.json"),versions=[mind.identity,panel.identity,repair.teacher().identity],
             cap=CAP,primary=PRIMARY,guest=targets.INTERPRETER_SHA)


def acceptable(rows,goals):
    return len(rows)==len(goals)and all(v["ran"] and lab.equal(v["value"],y)for v,y in zip(rows,goals))


def stable(rows,goals):
    return len(rows)==len(goals)and all(v["ran"] or v["error"]not in UNKNOWN for v in rows)


def join(source,changes):
    ordered=sorted(changes,key=lambda a:a.start,reverse=True)
    data=source
    limit=len(data.encode())
    for item in ordered:
        require(item.end<=limit and 0<=item.start<=item.end,"Overlapping changes")
        data=item.apply(data)
        limit=item.start
    before=data
    for item in reversed(ordered):before=item.reverse().apply(before)
    require(before==source,"Wrong inverse")
    return data


def inquiry(source,public,mind,panel):
    # The proposer receives only an earlier projection and explicit public literals.
    failures=[]
    decisions={}
    readings={}
    unknown=False
    changes={}
    chosen={}
    stats=Counter()
    for name,pairs in sorted(public.items()):
        r=repair.investigate(source,name,pairs,mind=mind,panel=panel,budget=CAP,methods=POLICIES,
              exact_types=True,shared_ops=True)
        stats.update(programs=r.statistics["attempted"],fuel=r.statistics["cpu_fuel"],
                     trials=r.statistics["offered"],unknown=r.statistics["unknown"],
                     deferred=r.statistics["longer_probes"])
        earlier=r.original["raw"]
        results=earlier["observed"]
        confirm=acceptable(results,r.expected)
        if not stable(results,r.expected):unknown=True
        if not confirm:failures.append(name)
        readings[name]=dict(observed=earlier,held=r.original["reason"],matched=confirm,order=r.schedules,
             counts={m:c["passes"] for m,c in r.decisions.items()},offered={m:c["offered"]for m,c in r.decisions.items()},
             witnesses={k:dict(p=r.catalog[k].action.brief(),reading=r.final[k].summary())
             for k in {v["proposal"]for v in r.decisions.values()if v["proposal"]} },
             actual=str(r.statistics.get("experience","")),execution=r.statistics["execution"])
        for method in POLICIES:
            if confirm:continue
            candidate=r.selection(method)
            if not candidate:continue
            require(candidate.id in r.schedules[method]and len(r.schedules[method])<=CAP and
                    r.final[candidate.id].origin.get("encoding")=="python.literals.1"and
                    r.final[candidate.id].matched(r.expected),"Unobserved edit")
            chosen.setdefault(method,{})[name]=candidate.action
    if not unknown and failures:
        for method,proposals in chosen.items():
            if set(proposals)!=set(failures):continue
            result=join(source,list(proposals.values()))
            code=digest(result.encode())
            changes[code]=result
            decisions[method]=dict(choice=code,steps={name:a.identity for name,a in proposals.items()})
    confirmations={k:{}for k in changes}
    verified=set(changes)
    for name,pairs in sorted(public.items()):
        if not changes:break
        calls=[x for x,y in pairs]
        expected=[y for x,y in pairs]
        replies,cost=lab.execute(list(changes.values()),name,calls,mode="exact",exact_types=True)
        stats.update(fuel=cost["fuel"],replays=len(replies))
        for code,reply in zip(changes,replies,strict=True):
            require(code==reply.source and calls==reply.calls,"Unbound public receipt")
            confirmations[code][name]=reply.summary()
            if not reply.matched(expected):
                verified.discard(code)
    chosen_cases={k:v for k,v in decisions.items()if v["choice"]in verified}
    return dict(projection=digest(source.encode()),initial=readings,failures=failures,unknown=unknown,
        joint=confirmations,decisions=chosen_cases,proposed=decisions,changes={k:v for k,v in changes.items()if k in verified},
        work=stats)


def attempt(item,mind,panel):
    if "unavailable"in item:return dict(unsupported=item["unavailable"])
    start=time.monotonic()
    try:out=inquiry(item["source"],item["public"],mind,panel)
    except EXCEPTIONS as e:
        out=dict(failure=type(e).__name__+" "+str(e)[:150])
    out.update(ms=round(1000*(time.monotonic()-start),3))
    return out


def predict(index):
    start=time.monotonic()
    mind=Joint()
    panel=Population("code")
    rows=examples(index)
    config=controls(mind,panel)
    config["set"]=sha(DEST/f"set-{index}.json")
    root=FOLDER/"decisions"/str(index)
    tag=seal(root/"policy.json",config)
    receipts={}
    for i,item in enumerate(rows):
        code=item["id"]
        result=root/(code+".json")
        if result.exists():
            previous=read(result)
            require(previous["policy"]==tag and previous["earlier"]==item["earlier"],"Mismatched resumption")
            receipts[code]=sha(result)
        else:
            outcome=attempt(item,mind,panel)
            receipts[code]=seal(result,dict(policy=tag,earlier=item["earlier"],output=outcome))
        if (i+1)%30==0:print(index,i+1,round(time.monotonic()-start,1),flush=True)
    require(key(config)==key(dict(**controls(mind,panel),set=sha(DEST/f"set-{index}.json"))),"Proposer changed")
    seal(DEST/f"submission-{index}.json",dict(source=tag,records=receipts))
    print("sealed",index,len(rows),round(time.monotonic()-start,1),flush=True)


def finish():
    declaration=controls(Joint(),Population("code"))
    visited=set()
    files={}
    for i in range(UNITS):
        policy=FOLDER/"decisions"/str(i)
        record=DEST/f"submission-{i}.json"
        data=read(record)
        version=read(policy/"policy.json")
        require(data["source"]==sha(policy/"policy.json")and
                key(version)==key(dict(**declaration,set=sha(DEST/f"set-{i}.json"))),"Unknown submission")
        batch={v["id"]:v for v in examples(i)}
        require(set(data["records"])==set(batch) and not set(batch)&visited,"Missing or repeated program")
        visited.update(batch)
        for label,pin in data["records"].items():
            f=policy/(label+".json")
            require(sha(f)==pin and read(f)["policy"]==data["source"],"Changed result")
        files[record.name]=sha(record)
    expected=read(DEST/"register.json")
    require(len(visited)==sum(expected["count"]),"Partial evaluation")
    tag=seal(DEST/"commit.json",dict(files=files,configuration=declaration,n=len(visited),
               roster=sha(DEST/"register.json"),reserved=expected["reserved"]))
    print(tag,len(visited),flush=True)


if __name__=="__main__":
    if sys.argv[1]=="predict":predict(int(sys.argv[2]))
    if sys.argv[1]=="commit":finish()
