"""Grade the precommitted second-stage repairs on the identical sealed assignment roster."""
from __future__ import annotations

from collections import Counter
import sys
import time
import numpy as np
from forma import lab
from forma.paths import read,key,digest,require,sha,seal,canonical
from .classroom import DEST,FOLDER,UNITS
from .student_judge import records
from .value_submit import HERE,TEMP,TREATMENTS,pins


def assemble(source,stages,tag):
    chosen=[]
    original=source.encode()
    for name,evidence in stages.items():
        selected=evidence["selected"][tag]
        require(selected in evidence["methods"][tag]and len(evidence["methods"][tag])<=16,"Different policy")
        proposal=evidence["options"][selected]
        operation=proposal["change"]
        start,end=operation["byte_range"]
        before=operation["old"].encode()
        now=operation["new"].encode()
        require(start>=0 and end<=len(original)and original[start:end]==before and
               digest(original[:start]+now+original[end:])==selected,"Wrong inserted program")
        witness=evidence["checks"][selected]
        require(witness["source"]==selected and witness["target"]==name and
                witness["producer"]["mode"]=="exact","Wrong individual witness")
        if tag!="more":
            measure=evidence["observed"]
            require(measure["source"]==digest(original)and measure["target"]==name and len(measure["changes"])<=48
                    and measure["typed"]and len(evidence["experiments"][tag])<=3 and
                    all(z.get("used",0)<=256 for z in evidence["experiments"][tag]),"Budget or version")
        chosen.append((start,end,now))
    candidate=original
    limit=len(candidate)
    for begin,finish,revised in sorted(chosen,reverse=True):
        require(finish<=limit,"Crossed edits")
        candidate=candidate[:begin]+revised+candidate[finish:]
        limit=begin
    require(candidate!=original,"Missing change")
    return candidate.decode()


def grade(data,earlier,attempt,reserved):
    eligible=(earlier["state"]=="supported" and not earlier["error"] and
          not earlier["unknown"] and "full"not in earlier["selected"]and
          earlier["assessment"][earlier["input"]]["public_fault"])
    if attempt["stage"]!="attempted":
        return dict(state=attempt["stage"],eligible=eligible,error=attempt.get("reason"))
    require(earlier["state"]=="supported" and not earlier["error"] and
          not earlier["unknown"] and "full"not in earlier["selected"],"Rejected retry")
    source=data["source"]
    first=digest(source.encode())
    require(first==earlier["input"],"Mismatched first-stage results")
    versions=attempt["changes"]
    results={k:{}for k in versions}
    decisions=attempt["selected"]
    require(set(decisions)<=set(TREATMENTS)and set(decisions.values())==set(versions),"Different choices")
    for policy,code in decisions.items():
        candidate=assemble(source,attempt["subjects"],policy)
        require(versions[code]==candidate and code==digest(candidate.encode()),"Replay failed")
    for subject,visible in data["public"].items():
        if not versions:break
        pairs=[*visible,*reserved[subject]]
        inputs=[x for x,y in pairs]
        want=[y for x,y in pairs]
        actual,cost=lab.execute(list(versions.values()),subject,inputs,mode="exact",exact_types=True)
        for tag,outcome in zip(versions,actual,strict=True):
            claimed=attempt["public"][subject][tag]
            require(tag==outcome.source==claimed["source"] and claimed["input"]==key(inputs[:len(visible)]) and
                    claimed["producer"]["mode"]=="exact" and len(claimed["observed"])==len(visible)and
                    all(v["ran"]and lab.equal(v["value"],y) for v,y in zip(claimed["observed"],want)),
                    "Detached joint observation")
            flags=outcome.flags(want)
            results[tag][subject]=dict(n=len(visible),passed=flags,reply=outcome.summary())
    summaries={}
    old=earlier["assessment"][first]
    for name,h in decisions.items():
        table=results[h]
        require(set(table)==set(data["public"]),"Partial program evidence")
        agreement=all(all(v["passed"][:v["n"]])for v in table.values())
        unseen=all(all(v["passed"][v["n"]:])for v in table.values())
        unresolved=any(len(v["passed"])!=len(v["reply"]["observed"])for v in table.values())
        lost=0
        for subject,v in table.items():
            previous=earlier["measurements"][first][subject]["checks"]
            lost+=sum(int(a is True and not b)for a,b in zip(previous,v["passed"],strict=True))
        summaries[name]=dict(source=h,public=agreement,held=unseen,missing=unresolved,lost=lost,
             matched=agreement and unseen,new_repair=bool(agreement and unseen and old["faulty"]))
    info=Counter()
    for name,f in attempt["subjects"].items():
        info["functions"]+=1
        info["unknown"]+=int(bool(f["problem"]))
        info["branches"]+=len(f["observed"].get("changes",[]))
        info["fuel"]+=f["costs"].get("fuel",0)+f["observed"].get("cost",0)+f["control_cost"]["fuel"]
        info["expressions"]+=sum(r.get("used",0)for l in f["experiments"].values()for r in l)
        info["situations"]+=len(f["experiments"].get("shared",[]))
        info["had_evidence"]+=int(bool(f["experiments"].get("shared")))
        for k,l in f["methods"].items():info[k]+=len(l)
    return dict(state=attempt["stage"],eligible=eligible,decisions=summaries,initial=old,
            details=results,ms=attempt["ms"],costs=info,origin=first,syntax=data["exact_tree"])


def audit(index):
    prior=FOLDER/"judgments"/f"{index}.json"
    require(sha(prior)==read(DEST/f"scored-{index}.json")["batch"],"Primary score changed")
    a=read(prior)["cases"]
    contract=HERE/"commit.json"
    frozen=read(contract)
    assignment=HERE/f"submitted-{index}.json"
    require(sha(assignment)==frozen["files"][assignment.name] and key(pins())==key(frozen["setup"]),"Unknown procedure")
    data=read(assignment)
    start=time.monotonic()
    runs={}
    for task,code,entry,_,held,_ in records(index):
        file=TEMP/str(index)/(code+".json")
        require(data["records"][code]==sha(file),"Changed supplemental submission")
        info=grade(entry,a[code],read(file)["result"],held)
        runs[code]=dict(question=task,**info)
    ledger=seal(TEMP/"audited"/f"{index}.json",runs)
    h=seal(HERE/f"audited-{index}.json",dict(data=ledger,main=sha(prior),source=sha(contract),script=sha(__file__)))
    print("verified",index,len(runs),round(time.monotonic()-start,1),h,flush=True)


def report():
    outcomes={}
    for index in range(UNITS):
        loc=TEMP/"audited"/f"{index}.json"
        data=read(HERE/f"audited-{index}.json")
        require(sha(loc)==data["data"] and data["script"]==sha(__file__)and
                data["source"]==sha(HERE/"commit.json"),"Invalid replay")
        rows=read(loc)
        require(not set(rows)&set(outcomes),"Duplicate attribution")
        outcomes.update(rows)
    require(len(outcomes)==read(DEST/"commit.json")["n"],"Lost subjects")
    def score(data):
        active=[t for t in data if t["state"]=="attempted"]
        metrics={}
        costs=Counter()
        for row in active:costs.update(row["costs"])
        for method in TREATMENTS:
            submitted=[r["decisions"][method]for r in active if method in r["decisions"]]
            metrics[method]=dict(changed=len(submitted),repaired=sum(t["new_repair"]for t in submitted),
                    agreements=sum(t["matched"]for t in submitted),unverified=sum(not t["matched"] for t in submitted),
                    lost=sum(t["lost"]>0 for t in submitted),missing=sum(t["missing"]for t in submitted),
                    rechecks_failed=sum(not t["public"]for t in submitted))
        return dict(scheduled=len(data),states=Counter(t["state"]for t in data),
               effects=costs,retry_if_known=sum(t["eligible"]for t in data),
               errors=Counter(t["error"]for t in data if t.get("error")),
               elapsed=np.percentile([t["ms"] for t in active],[50,95]).tolist() if active else None,methods=metrics)
    groups=sorted(set(r["question"]for r in outcomes.values()))
    by={g:score([t for t in outcomes.values()if t["question"]==g])for g in groups}
    all_cases=score(list(outcomes.values()))
    seen={}
    for code,r in sorted(outcomes.items()):
        if r["state"]=="attempted":seen.setdefault((r["question"],r["syntax"]),r)
    distinct=score(list(seen.values()))
    answer=dict(comparison=sha(DEST/"results.json"),submissions=sha(HERE/"commit.json"),all=all_cases,
              assigned=by,unique_attempted=distinct,script=sha(__file__),
              scope="An extra chance after a public failure. Report additional cost and overfitting.")
    print(all_cases,flush=True)
    for name,t in by.items():print(name,{k:r["repaired"]for k,r in t["methods"].items()},flush=True)
    print(seal(HERE/"results.json",answer))


if __name__=="__main__":
    if sys.argv[1]=="audit":audit(int(sys.argv[2]))
    if sys.argv[1]=="report":report()
