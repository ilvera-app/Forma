"""Conditional second stage on the original public inputs, without visibility of the extra calls."""
from __future__ import annotations

from collections import Counter
import sys
import time
from pathlib import Path

from forma import invent,instrument,lab,repair,imagine,concepts,python_edge
from forma.joint import Joint
from forma.paths import read,key,digest,require,sha,seal,canonical,HOME,MODELS

from .classroom import DEST,FOLDER,examples,UNITS
from .student_predict import join

HERE=DEST/"value_study"
TEMP=FOLDER/"value_study"
TREATMENTS=(*invent.TREATMENTS,"more")
DOCUMENT=Path(__file__).with_name("VALUES.md")


def pins():
    return dict(script=sha(__file__),contract=sha(DOCUMENT),main=sha(DEST/"register.json"),
            control=repair.teacher().identity,learner=sha(MODELS/"whole.npz"),strategy=TREATMENTS,
            code={k.__name__:sha(k.__file__)for k in (invent,instrument,lab,repair,imagine,concepts,python_edge)})


def additional(source,target,pairs,expected_prefix):
    calls,expected=map(list,zip(*pairs))
    (trace,),cost=lab.execute([source],target,calls,mode="trace",maximum=1800,exact_types=True)
    profile=lab.coverage(trace,expected)
    bank,ordered,stats=repair.propose(source,target,profile,repair.teacher(),shared_ops=True,maximum=80)
    require(expected_prefix==ordered["full"][:64],"Changed baseline")
    extra={}
    for i in ordered["full"][64:]:
        item=bank[i]
        e=digest(item.source.encode())
        extra[e]=(item.action,item.source,dict(change=item.action.brief(),candidate=e))
    return extra,cost


def apply(source,public,first,model):
    if "unsupported"in first or "failure"in first:return dict(stage="unavailable")
    if "full"in first["decisions"]:return dict(stage="earlier proposal retained")
    if first["unknown"]:return dict(stage="unknown baseline")
    if not first["failures"]:return dict(stage="no visible fault")
    require(digest(source.encode())==first["projection"],"Detached source")
    start=time.monotonic()
    pending={k:[]for k in TREATMENTS}
    records={}
    for target in first["failures"]:
        earlier=first["initial"][target]
        args,outcomes=repair.observations(public[target])
        independent=list(zip(args,outcomes,strict=True))
        controls,cost=additional(source,target,independent,earlier["order"]["full"])
        data,fixed=invent.inspect(source,target,independent,typed=True,mind=model,methods=invent.TREATMENTS,
                      prior=earlier["observed"],extra=controls)
        data["control_cost"]=cost
        records[target]=data
        for label,chosen in data["selected"].items():
            if chosen:pending[label].append(fixed[chosen][0])
    active={}
    combined={}
    for label,steps in pending.items():
        if len(steps)!=len(records):continue
        material=join(source,steps)
        tag=digest(material.encode())
        active[label]=tag
        combined[tag]=material
    checked={}
    confirmed=set(combined)
    if combined:
        for target,rows in public.items():
            calls=[a for a,y in rows]
            expected=[y for a,y in rows]
            replies,cost=lab.execute(list(combined.values()),target,calls,mode="exact",exact_types=True)
            checked[target]={}
            for h,outcome in zip(combined,replies,strict=True):
                require(outcome.source==h and outcome.calls==calls,"Unobserved joint repair")
                checked[target][h]=outcome.summary()
                if not outcome.matched(expected):
                    confirmed.discard(h)
    return dict(stage="attempted",subjects=records,public=checked,offered=active,
            selected={m:v for m,v in active.items()if v in confirmed},
            changes={h:combined[h]for h in confirmed},ms=round(1000*(time.monotonic()-start),3))

def predict(index,stage=False):
    require(not (DEST/"results.json").exists(),"Supplement requires unopened results")
    started=time.monotonic()
    root=FOLDER/"decisions"/str(index)
    model=Joint()
    config=pins()
    tag=seal(HERE/f"policy-{index}.json",dict(first=sha(root/"policy.json"),inputs=sha(DEST/f"set-{index}.json"),setup=config))
    records={}
    cases=examples(index)
    for i,entry in enumerate(cases):
        code=entry["id"]
        earlier=root/(code+".json")
        if not earlier.exists() and stage:break
        receipt=TEMP/str(index)/(code+".json")
        need=sha(earlier)
        if receipt.exists():
            prior=read(receipt)
            require(prior["policy"]==tag and need==prior["submission"],"Different observation")
            records[code]=sha(receipt)
        else:
            data=read(earlier)
            require(data["policy"]==sha(root/"policy.json")and data["earlier"]==entry["earlier"],"Mismatched inputs")
            try:
                version=apply(entry.get("source"),entry.get("public"),data["output"],model)
            except instrument.FAILURES as exc:
                version=dict(stage="exception",reason=type(exc).__name__+" "+str(exc)[:160])
            records[code]=seal(receipt,dict(policy=tag,submission=need,result=version))
        if (i+1)%40==0:print(index,len(records),round(time.monotonic()-started,1),flush=True)
    require(pins()==config,"Changed world")
    if len(cases)==len(records):seal(HERE/f"submitted-{index}.json",dict(policy=tag,records=records))
    print("ready",index,len(records),round(time.monotonic()-started,1),flush=True)


def commit():
    earlier=read(DEST/"commit.json")
    approved={}
    parameters=pins()
    states=Counter()
    for i in range(UNITS):
        forms=DEST/f"submission-{i}.json"
        source=read(forms)
        require(sha(forms)==earlier["files"][forms.name],"Changed initial procedure")
        file=HERE/f"submitted-{i}.json"
        data=read(file)
        protocol=HERE/f"policy-{i}.json"
        info=read(protocol)
        require(data["policy"]==sha(protocol)and info["first"]==source["source"] and
                key(parameters)==key(info["setup"])and set(data["records"])==set(source["records"]),"Changed procedure")
        for code,pin in data["records"].items():
            f=TEMP/str(i)/(code+".json")
            record=read(f)
            require(record["submission"]==source["records"][code] and pin==sha(f) and
                    record["policy"]==sha(protocol),"Mixed decision")
            states[record["result"]["stage"]]+=1
        approved[file.name]=sha(file)
    require(sum(states.values())==earlier["n"],"Lost cases")
    print(states)
    print(seal(HERE/"commit.json",dict(files=approved,setup=parameters,original=sha(DEST/"commit.json"),states=states)))


if __name__=="__main__":
    if sys.argv[1]=="predict":
        for raw in sys.argv[2:]:predict(int(raw))
    if sys.argv[1]=="available":
        for raw in sys.argv[2:]:predict(int(raw),True)
    if sys.argv[1]=="commit":commit()
