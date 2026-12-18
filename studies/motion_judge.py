"""Independent observations, algebraic challenges and actual guest runs."""
from __future__ import annotations

from collections import Counter,defaultdict
from dataclasses import replace
from pathlib import Path
import sys
import time
import numpy as np

from .motion import N,FOLDS,OUT,CACHE,commit,oracle
from forma import motion,targets
from forma.motion import Machine,Outside
from forma.concepts import Term,execute
from forma.paths import sha,seal,key,read,require


def physical(spec,endpoint):
    return Machine(tuple(spec["first"]),tuple(tuple(tuple(r)for r in m)
                 for m in spec["coefficients"]),1,tuple(spec[endpoint]),1)


def challenge(m,world,role):
    l=physical(world,role)
    actual=motion.compare(l,m)
    if not actual["equivalent"]:
        w=actual["word"]
        require(str(oracle(w,world,role))==actual["values"][0] and actual["values"][0]!=actual["values"][1],
                "Incorrect algebraic witness")
    # Change an observable coefficient independently. Zero systems may not notice.
    alt=replace(m,readout=(m.readout[0]+m.scale,*m.readout[1:]))
    check=motion.compare(m,alt)
    if not check["equivalent"]:
        word=check["word"]
        cert=tuple(str(v.value(v.coordinates(word)))for v in (m,alt))
        require(cert[0]!=cert[1]and list(cert)==check["values"],"Wrong counterexample")
    return dict(direct=actual,mutation=check)


def grade(worker):
    fixed=read(OUT/"decisions.json")
    stamp=sha(OUT/"decisions.json")
    require(fixed["pin"]==sha(OUT/"start.json"),"Changed setup")
    started=time.perf_counter()
    units={}
    cases=[]
    for i in range(worker,N,FOLDS):
        source=read(OUT/"start.json")["roster"][i]
        spec=CACHE/"hidden"/(str(i)+".json")
        queries=CACHE/"unseen"/(str(i)+".json")
        require(sha(spec)==source["source"]and sha(queries)==source["grade"],"Different test")
        world=read(spec)
        calls=tuple([word]for word in read(queries))
        for phase,role in (("initial","original"),("transfer","revised")):
            path=CACHE/phase/(str(i)+".json")
            require(fixed["submissions"][phase][i]==sha(path),"Another decision")
            response=read(path)
            outputs=[oracle(row[0],world,role)for row in calls]
            valid=all(type(x)is int and x.bit_length()<=128 for x in outputs)
            arms={}
            for name,r in response["arms"].items():
                item=r["unit"]
                d=dict(present=bool(item),ms=r["ms"],error=r["reason"],proof=None)
                if item:
                    term=Term.read(item["term"])
                    unit=targets.Unit("observe",("events",),term,calls)
                    require(unit.text()==item["source"],"Changed program")
                    fingerprint=unit.receipt()
                    units[fingerprint]=unit
                    d.update(id=fingerprint,sim=execute(term,calls),size=term.size)
                    if term.name=="history":
                        model=motion.unpack(term.atom)
                        d.update(width=model.width,degree=model.degree,proof=challenge(model,world,role))
                arms[name]=d
            cases.append(dict(index=i,width=len(world["first"]),degree=len(world["coefficients"])-1,
                changed=world["original"]!=world["revised"],phase=phase,arms=arms,
                observations=response["experiments"],expected=outputs,valid=valid))
    print("prepared",worker,len(cases),len(units),flush=True)
    records={}
    logs=[]
    keys=list(units)
    def assess(ids):
        prepared=[units[v]for v in ids]
        observations,receipt=targets.guest().evaluate(prepared)
        if receipt["state"]!="ran" and len(ids)>1:
            logs.append(dict(status=receipt,confirmation="retry smaller batch"))
            mid=len(ids)//2
            assess(ids[:mid]);assess(ids[mid:])
            return
        logs.append(dict(status=receipt,checked=ids))
        for k,r in zip(ids,observations,strict=True):records[k]=r
    for j in range(0,len(keys),14):
        assess(keys[j:j+14])
    for case in cases:
        for record in case["arms"].values():
            if not record["present"]:continue
            log=records[record["id"]]
            expected=case["expected"]
            record.update(guest=log,observed=log is not None,simulated=record["sim"]is not None,
                     reproduced=log is not None and key(log)==key(record["sim"]),
                     matching=sum(int(type(y)is int and y==want) for y,want in zip(log or [],expected)),
                     all_matched=log is not None and key(log)==key(expected))
    audit=seal(CACHE/f"observed-{worker}.json",dict(cases=cases,checks=logs,study=stamp,script=sha(__file__)))
    print("graded",worker,audit,round(time.perf_counter()-started,3),flush=True)


def dist(v):
    if not v:return []
    return np.percentile(v,[0,50,95,100]).tolist()


def table(rows):
    summary={}
    for arm in rows[0]["arms"]:
        p=[r["arms"][arm]for r in rows]
        q=[e for e in p if e["present"]]
        proofs=[e["proof"]for e in q if e["proof"]]
        changed=[e for e in proofs if not e["mutation"]["equivalent"]]
        summary[arm]=dict(total=len(p),present=len(q),errors=Counter(e["error"]for e in p if e["error"]),
             observed=sum(a["observed"]for a in q),replay=sum(a["reproduced"]for a in q),
             matched=sum(a["all_matched"]for a in q),tests=sum(a["matching"]for a in q),
             proved=sum(bool(a["direct"]["equivalent"])for a in proofs),refuted=sum(
                       not a["direct"]["equivalent"]for a in proofs),altered=len(changed),
             ranks=Counter(str(e.get("width","expression"))for e in q),
             time_ms=dist([a["ms"]for a in p]),size=dist([a["size"]for a in q]))
    return summary


def report():
    pin=commit()
    cases=[]
    files={}
    for i in range(FOLDS):
        p=CACHE/f"observed-{i}.json"
        data=read(p)
        require(data["script"]==sha(__file__)and data["study"]==pin,"Changed analysis")
        files[str(i)]=sha(p)
        cases.extend(data["cases"])
    require(len({(q["index"],q["phase"])for q in cases})==len(cases)==N*2,"Lost observations")
    result=dict(source=pin,grading=files,scorer=sha(__file__))
    for phase in ("initial","transfer"):
        sample=[a for a in cases if a["phase"]==phase]
        result[phase]=dict(summary=table(sample),invalid=sum(not a["valid"]for a in sample),
                difficulty={str(k):table([a for a in sample if a["width"]==k])for k in range(1,6)},
                changed=table([a for a in sample if a["changed"]]))
        if phase=="initial":
            notes=[r["observations"]for r in sample]
            result["acquisition"]=dict(cost=dist([t["charged"]for t in notes]),total=sum(t["charged"]for t in notes),
                    rejected=Counter(q["reason"]for q in notes if q["reason"]),
                    max_length=max(t["longest"]for t in notes),changed_coordinates=sum(
                    bool(t.get("changed_axes"))for t in notes))
        for k,v in result[phase]["summary"].items():
            print(phase,k,v["present"],v["matched"],v["replay"],v["proved"],v["refuted"],v["tests"],flush=True)
    print(result["acquisition"],seal(OUT/"results.json",result),flush=True)


if __name__=="__main__":
    if sys.argv[1]=="grade":grade(int(sys.argv[2]))
    if sys.argv[1]=="report":report()
