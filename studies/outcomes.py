"""Observe how real, working fit programs break after a structural intervention."""
from __future__ import annotations

from collections import Counter,defaultdict
import warnings
import json
import random
from pathlib import Path
import time,sys
from forma import lab,amend
from forma.experience import tasks
from forma.paths import HUMAN,HOME,STATE,MODELS,digest,key,sha,read,seal,save,atomic,canonical,require

BASE=STATE/"cause"
REPORT=HOME/"results"/"cause"
PROTOCOL=Path(__file__).with_name("CONDITIONING.md")
SOURCE=HUMAN/"raw/mbpp.jsonl"


def curriculum(part):
    require(part in ("fit","development"),"Forbidden data")
    chosen={x["id"]:x for x in tasks()if x["split"]==part and x["eligible"]}
    for raw in SOURCE.read_text("utf8").splitlines():
        task=json.loads(raw)
        s=chosen.get(task["task_id"])
        if s:yield dict(code=task["code"],subject=s["group"],identity=s["id"],function=s["name"],rows=s["rows"])


def damage(target,count=12):
    source=target["code"]
    name=target["function"]
    args=[a for a,y in target["rows"]]
    results=[y for a,y in target["rows"]]
    study=dict(cases=len(args),function=name,raw=key(target))
    try:
        lab.limits(source,name)
        (truth,),effort=lab.execute([source],name,args)
        study["teacher"]=truth.summary()
        if not truth.matched(results):
            return dict(study,skip="original did not demonstrate every output")
        p=amend.Program(source,name)
        candidates=p.enumerate()
        rng=random.Random(int(key([target["identity"],"tutor"])[:8],16))
        kinds=defaultdict(list)
        for a in candidates:kinds[a.rule].append(a)
        for group in kinds.values():rng.shuffle(group)
        mutations=[]
        used=[]
        while len(mutations)<count and any(kinds.values()):
            labels=sorted(kinds)
            rng.shuffle(labels)
            for label in labels:
                if not kinds[label]:continue
                a=kinds[label].pop()
                try:
                    other=amend.validate(source,a)
                    lab.limits(other,name)
                    if amend.functional_equal(other,source):continue
                except (TypeError,ValueError,RecursionError):continue
                used.append(a)
                mutations.append(other)
                if len(mutations)>=count:break
        if not mutations:return dict(study,skip="no applicable damage")
        logs,additional=lab.execute(mutations,name,args,mode="trace",maximum=650,size=12)
        response=[]
        for code,change,record in zip(mutations,used,logs,strict=True):
            flags=record.flags(results)
            failure=bool(len(record.results)==len(args) and not all(flags[:-1])
                          and any(not ok and entry["error"]!="_Over"
                                  for ok,entry in zip(flags[:-1],record.results)))
            response.append(dict(action=change.brief(),source=code,record=record.summary(),
                     failures=flags,exposed=failure,group=target["subject"]))
        return dict(study,altered=response,extra=additional)
    except (ValueError,RecursionError,OverflowError,SyntaxError,TypeError)as e:
        return dict(study,skip=str(e)[:150])


def lock():
    return dict(code=sha(__file__),contract=sha(PROTOCOL),source=sha(SOURCE),lab=sha(lab.__file__),
                changes=sha(amend.__file__),selection=sha(HOME/"forma"/"experience.py"))


def run(part,shard,n):
    require(part in ("fit","development") and 0<=shard<n<=12,"Invalid assignment")
    fingerprint=lock()
    all_tasks=list(curriculum(part))
    ids={}
    start=time.monotonic()
    stats=Counter()
    for i,rec in enumerate(all_tasks[shard::n]):
        ident=rec["identity"]
        f=BASE/part/(str(ident)+".json")
        if not f.exists():
            result=damage(rec)
            atomic(f,canonical(dict(result,plan=key(fingerprint))))
        row=read(f)
        require(row["plan"]==key(fingerprint)and row["raw"]==key(rec),"Changed curriculum")
        stats["teacher"]+=int("altered"in row)
        stats["cases"]+=1
        stats["damaged"]+=sum(r["exposed"]for r in row.get("altered",[]))
        ids[str(ident)]=sha(f)
        if i%30==0:print(part,shard,i+1,stats,round(time.monotonic()-start,1),flush=True)
    require(fingerprint==lock(),"Changed training code")
    seal(REPORT/f"outcomes-{part}-{shard}.json",dict(files=ids,policy=fingerprint,counts=stats,total=n))
    print("complete",part,shard,stats,flush=True)


def successes(part):
    pins={}
    for i in range(10):
        f=REPORT/f"outcomes-{part}-{i}.json"
        data=read(f)
        require(data["policy"]==lock()and not set(pins)&set(data["files"]),"Changed or duplicated examples")
        pins.update(data["files"])
        if data["total"]==i+1:break
    for target in curriculum(part):
        i=target["identity"]
        f=BASE/part/(str(i)+".json")
        require(sha(f)==pins[str(i)],"Altered story")
        row=read(f)
        require(key(target)==row["raw"],"Wrong example")
        if "altered"in row:yield target,row["altered"]


if __name__=="__main__":
    run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
