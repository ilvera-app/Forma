"""Independent whole-submission replay. Only previously committed outputs may be scored."""
from __future__ import annotations

from collections import Counter
import sys
import time
import json

import numpy as np
from forma import lab,targets
from forma.paths import canonical,sha,key,require,seal,read,digest
from .classroom import DEST,FOLDER,STUDY,UNITS,examples,projection,corpus


def records(index):
    start=DEST/"commit.json"
    require(sha(start)==read(DEST/"value_study/commit.json")["original"],"Unsealed additional study")
    contract=read(start)
    require(sha(DEST/"register.json")==contract["roster"]and contract["configuration"]["guest"]==targets.INTERPRETER_SHA
            and sha(FOLDER/"reserved.json")==contract["reserved"],"Changed evidence")
    scheduled=read(DEST/"register.json")
    require(sha(FOLDER/"questions.json")==scheduled["public"] and scheduled["contract"]==sha(STUDY),
            "Changed roster")
    file=DEST/f"submission-{index}.json"
    require(sha(file)==contract["files"][file.name],"Partial or revised submission")
    label=read(file)
    base=FOLDER/"decisions"/str(index)
    inputs=read(FOLDER/"questions.json")
    assigned=inputs["students"][index::UNITS]
    hidden=read(FOLDER/"reserved.json")
    require(sha(base/"policy.json")==label["source"],"Changed model")
    with corpus("student")as z:
        for record,item in zip(assigned,examples(index),strict=True):
            ident=record["id"]
            group=str(record["question"])
            path=base/(ident+".json")
            require(item["id"]==ident and sha(path)==label["records"][ident],"Wrong decision")
            response=read(path)
            raw=z.read(record["member"])
            require(response["earlier"]==item["earlier"]==digest(raw)and response["policy"]==label["source"],
                    "Source mismatch")
            if "unavailable"not in item:
                require(inputs["calls"][group]==item["public"],"Changed public examples")
                earlier=projection(raw,item["public"])
                require(all(earlier[k]==item[k]for k in earlier),"Unexpected projection")
            yield group,ident,item,response["output"],hidden[group],contract["configuration"]["ordering"]


def reconstructed(source,record,policy):
    """Apply the registered byte edits independently and reject crossed evidence."""
    assignment=record["decisions"][policy]
    chosen=assignment["choice"]
    require(set(record["failures"])==set(assignment["steps"]) and assignment==record["proposed"][policy],
            "Dropped obligation")
    material=source.encode()
    steps=[]
    for target,ident in assignment["steps"].items():
        facts=record["initial"][target]
        require(ident in facts["order"][policy]and len(facts["order"][policy])<=64,"Unscheduled edit")
        op=facts["witnesses"][ident]
        proof=op["reading"]
        edit=op["p"]
        first,last=edit["byte_range"]
        require(first>=0 and last>=first and last<=len(material)and
                material[first:last]==edit["old"].encode()and
                key([first,last,edit["old"],edit["new"]])==ident,"Wrong span")
        hypothetical=material[:first]+edit["new"].encode()+material[last:]
        require(proof["source"]==digest(hypothetical)and proof["target"]==target and
                proof["producer"]["mode"]=="exact","Wrong proposal receipt")
        steps.append((first,last,edit["new"].encode()))
    current=material
    limit=len(current)
    for first,last,data in sorted(steps,reverse=True):
        require(last<=limit,"Overlapping corrections")
        current=current[:first]+data+current[last:]
        limit=first
    require(digest(current)==chosen and current!=material and current==record["changes"][chosen].encode(),
            "Detached realization")
    return chosen


def review(item,result,private,policies):
    if "unavailable"in item:
        require(result.get("unsupported")==item["unavailable"],"Unreported exclusion")
        return dict(state="unsupported",reason=item["unavailable"])
    earlier=item["source"]
    first=digest(earlier.encode())
    if "failure"in result:
        require("decisions"not in result,"Exception with preview")
        result=dict(**result,projection=first,decisions={},changes={},unknown=True,work={},initial={})
    public=item["public"]
    require(result["projection"]==first and set(public)==set(private),"Obligations changed")
    choices={k:reconstructed(earlier,result,k)for k in result["decisions"]}
    require(set(choices)<=set(policies)and set(choices.values())==set(result["changes"]),"Hidden alternative")
    versions={first:earlier,**result["changes"]}
    measured={h:{}for h in versions}
    commitments={h:[]for h in versions}
    extra={h:[]for h in versions}
    for target,seen in public.items():
        new=private[target]
        cases=[*seen,*new]
        calls=[x for x,v in cases]
        expected=[v for x,v in cases]
        require(len(seen)and len(new),"Empty split")
        # No probe insertion, no feedback, no early stopping.
        replies,cost=lab.execute(list(versions.values()),target,calls,mode="exact",exact_types=True)
        for h,observation in zip(versions,replies,strict=True):
            require(observation.source==h and observation.name==target and key(calls)==key(observation.calls),
                    "Misassigned observation")
            require(observation.origin.get("encoding")=="python.literals.1","Type erasure")
            replies_ok=observation.flags(expected)
            if len(observation.results)!=len(cases):
                checks=[None]*len(cases)
            else:
                checks=[ok if r["ran"] or r["error"]not in
                        {"MemoryError","RecursionError","NotImplementedError","ImportError",
                         "NameError","ModuleNotFoundError","_Over"} else None
                        for r,ok in zip(observation.results,replies_ok,strict=True)]
            commitments[h].extend(checks[:len(seen)])
            extra[h].extend(checks[len(seen):])
            measured[h][target]=dict(first=len(seen),checks=checks,trace=observation.summary())
            if h!=first:
                receipt=result["joint"][h][target]
                require(receipt["source"]==h and receipt["input"]==key(calls[:len(seen)]) and
                        len(receipt["observed"])==len(seen) and
                        all(v["ran"]and lab.equal(v["value"],y) for v,y in
                        zip(receipt["observed"],expected[:len(seen)],strict=True)),
                        "Offered change without visible verification")
    def outcome(seen,held):
        all_checks=seen+held
        return dict(public=all(seen),extra=all(held),complete=all(all_checks),
                    uncertain=any(v is None for v in all_checks),faulty=any(v is False for v in all_checks),
                    public_fault=any(v is False for v in seen),public_unknown=any(v is None for v in seen),
                    observed=sum(t is not None for t in all_checks),matched=sum(t is True for t in all_checks),
                    lost=sum(t is True and v is False for t,v in zip(commitments[first]+extra[first],all_checks)))
    assessment={h:outcome(commitments[h],extra[h])for h in versions}
    row=dict(state="supported",input=first,syntax=item["exact_tree"],role_signature=item["syntax"],
          dropped=item["projection"],selected=choices,assessment=assessment,measurements=measured,work=result["work"],
          milliseconds=result["ms"],error=result.get("failure"),unknown=result["unknown"])
    return row


def inspect(index):
    before=time.monotonic()
    stamp=sha(DEST/"commit.json")
    cases={}
    for i,(tag,code,data,result,held,methods)in enumerate(records(index)):
        cases[code]=dict(question=tag,**review(data,result,held,methods))
        if (i+1)%50==0:print(index,i+1,round(time.monotonic()-before,1),flush=True)
    require(sha(DEST/"commit.json")==stamp,"Decision changed")
    folder=FOLDER/"judgments"
    value=seal(folder/f"{index}.json",dict(cases=cases,stamp=stamp,script=sha(__file__)))
    seal(DEST/f"scored-{index}.json",dict(batch=value,script=sha(__file__),n=len(cases),commit=stamp))
    print("checked",index,len(cases),round(time.monotonic()-before,1),flush=True)


def summarize(rows,strategies):
    by=Counter(r["state"]for r in rows)
    valid=[r for r in rows if r["state"]=="supported"]
    failures=Counter(r["error"]for r in valid if r["error"])
    old=[r["assessment"][r["input"]]for r in valid]
    base=dict(n=len(rows),available=len(valid),excluded=by["unsupported"],exceptions=dict(failures),
          projected=sum(bool(r["dropped"])for r in valid),initial=sum(r["complete"]for r in old),
          initial_fault=sum(r["faulty"]for r in old),public_fault=sum(r["public_fault"]for r in old),
          apparent_then_failed=sum(r["public"]and r["faulty"]for r in old),
          public_unknown=sum(r["public_unknown"]for r in old),uncertain=sum(r["uncertain"]for r in old),
          elapsed_ms=np.percentile([r["milliseconds"]for r in valid],[50,95]).round(3).tolist(),
          policies={})
    counts=Counter()
    for r in valid:counts.update(r["work"])
    base.update(cost=dict(counts))
    for name in strategies:
        selected=passing=recovered=misses=flip=hidden=uncertain=lost=public_regressions=0
        changed_complete=added=0
        for r,source in zip(valid,old,strict=True):
            here=r["selected"].get(name)
            final=r["assessment"][here or r["input"]]
            passing+=final["complete"]
            if here:
                selected+=1
                recovered+=int(source["faulty"]and final["complete"])
                changed_complete+=final["complete"]
                misses+=int(not final["complete"])
                uncertain+=final["uncertain"]
                flip+=int(source["complete"]and not final["complete"])
                public_regressions+=int(not final["public"])
                lost+=int(final["lost"]>0)
                hidden+=int(final["public"]and not final["extra"])
        base["policies"][name]=dict(changed=selected,repaired=recovered,net=passing-base["initial"],
             changed_passed=changed_complete,unconfirmed=misses,wrong_on_extra_or_unknown=hidden,
             unexpected_unknown=uncertain,public_replays_disagreed=public_regressions,
             new_failures_on_calls=lost,regressed=flip,overall=passing)
    return base


def report():
    meta=read(DEST/"commit.json")
    raw={}
    for i in range(UNITS):
        receipt=read(DEST/f"scored-{i}.json")
        file=FOLDER/"judgments"/f"{i}.json"
        data=read(file)
        require(receipt["batch"]==sha(file)and receipt["script"]==sha(__file__)==data["script"]and
             receipt["commit"]==data["stamp"]==sha(DEST/"commit.json")and not set(raw)&set(data["cases"]),"Inputs changed")
        raw.update(data["cases"])
    require(len(raw)==meta["n"],"Lost cases")
    strategies=meta["configuration"]["ordering"]
    primary=meta["configuration"]["primary"]
    def summary(items):
        distinct={}
        for ident,row in sorted(items.items()):
            if row["state"]=="supported":distinct.setdefault((row["question"],row["syntax"]),row)
        return dict(all=summarize(list(items.values()),strategies),
                    distinct_supported=summarize(list(distinct.values()),strategies))
    results=summary(raw)
    public=read(FOLDER/"questions.json")["calls"]
    sealed=read(FOLDER/"reserved.json")
    repeats={}
    for task,targets_ in sealed.items():
        seen=duplicates=total=prior=0
        for subject,cases in targets_.items():
            before=public[task][subject]
            support={key(t)for t,y in before}
            duplicate_public=len(before)-len(support)
            prior+=duplicate_public
            seen+=len(before)
            total+=len(cases)
            for args,result in cases:
                duplicates+=int(key(args)in support)
                support.add(key(args))
        repeats[task]=dict(visible=seen,visible_repeats=prior,withheld=total,distinct_additional=total-duplicates)
    results["literal_calls"]=repeats
    results["tasks"]={str(i):summary({k:r for k,r in raw.items()if r["question"]==str(i)})for i in range(1,6)}
    results.update(provenance=sha(DEST/"commit.json"),script=sha(__file__),primary=primary,
                  excluded=Counter(r["reason"]for r in raw.values()if r["state"]!="supported"),
                  meaning="Exact types on the supplied self-contained cases. No implementation or release guarantee.")
    for name,v in results["all"]["policies"].items():print(name,v["changed"],v["repaired"],v["overall"],v["new_failures_on_calls"])
    for q,r in results["tasks"].items():
        v=r["all"]
        print("task",q,v["n"],v["available"],v["public_fault"],v["policies"][primary]["repaired"])
    print({k:v for k,v in results["all"].items()if k not in ("policies","cost")})
    print(seal(DEST/"results.json",results))


if __name__=="__main__":
    if sys.argv[1]=="inspect":inspect(int(sys.argv[2]))
    if sys.argv[1]=="report":report()
