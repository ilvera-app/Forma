from __future__ import annotations

import sys
import time
from collections import Counter

from .finite import *
from forma.concepts import execute
from .interrogate import profile
from forma.probe import choose_inputs,incorporate
from forma.intent import Goal


def predict():
    manifest=read(FOLDER/"dataset.json")
    policy=profile()
    require(manifest["pins"]["visible"]==sha(FOLDER/"visible.json") and
         manifest["pins"]["observed"]==sha(FOLDER/"observed.json"),"Changed public views")
    engine=Engineer()
    measured=read(FOLDER/"observed.json")
    results=[]
    for item in read(FOLDER/"visible.json"):
        row=control(item,measured,engine)
        results.append(row)
    path=FOLDER/"decisions.json"
    save(path,results)
    seal(DEST/"predicted.json",dict(pin=sha(path),policy=key(policy),script=sha(__file__)))
    print("sealed",len(results),flush=True)


def grade():
    policy=read(DEST/"predicted.json")
    require(policy["script"]==sha(__file__)and policy["pin"]==sha(FOLDER/"decisions.json"),"Changed submission")
    manifest=read(FOLDER/"dataset.json")
    for p,h in manifest["pins"].items():
        require(sha(FOLDER/(p+".json"))==h,"Changed task")
    docs=read(FOLDER/"decisions.json")
    originals=read(FOLDER/"original.json")
    hidden=read(FOLDER/"reserved.json")
    public=read(FOLDER/"visible.json")
    checks={}
    subjects=[]
    for task,record,actual in zip(public,docs,originals,strict=True):
        g=goal(task)
        name=record["id"]
        require(name==actual["id"],"Wrong interface")
        rows=[r for r,y in hidden[name]]
        targets=[y for r,y in hidden[name]]
        reference=Term.read(actual["relation"])
        y=execute(reference,rows)
        require(all(same(v,t)for v,t in zip(y,targets,strict=True)),"Wrong reference")
        estimates={}
        for label,r in record["methods"].items():
            query=r.get("record",[])
            require(len(query)<=2 and not ({v["receipt"]["case"] for v in query}&set(key(a)for a in rows)),
                    "Contamination")
            estimates[label]=dict(offered=False,queries=len(query),passed=False)
            if r.get("term"):
                unit=Unit(g.name,g.names,Term.read(r["term"]),rows)
                require(unit.text()==r["program"],"Prediction drift")
                checks[unit.receipt()]=unit
                estimates[label].update(offered=True,id=unit.receipt())
        subjects.append(dict(id=name,project=actual["project"],file=actual["path"],name=actual["name"],line=actual["line"],
                             checks=len(rows),scores=estimates))
    metadata={}
    ids=list(checks)
    for i in range(0,len(ids),6):
        group=ids[i:i+6]
        rows,proof=guest().evaluate([checks[k]for k in group])
        if proof["state"]!="ran":
            for k in group:
                answers,evidence=guest().evaluate([checks[k]])
                metadata[k]=answers[0]
        else:
            metadata.update(zip(group,rows))
    summary={}
    for mode in POLICIES:
        totals=Counter(solved=0,proposed=0,probes=0,miss=0)
        for row in subjects:
            predictor=row["scores"][mode]
            totals["probes"]+=predictor["queries"]
            if predictor["offered"]:
                totals["proposed"]+=1
                reply=metadata[predictor["id"]]
                correct=reply is not None and all(same(v,t)for v,(r,t)in zip(reply,hidden[row["id"]],strict=True))
                predictor["passed"]=correct
                totals["solved"]+=correct
                totals["miss"]+=not correct
        print(mode,dict(totals))
        summary[mode]=dict(totals)
    save(DEST/"outcomes.json",dict(inventory=manifest["inventory"],n=len(subjects),summary=summary,
             direct_visible_source=len(subjects),sources=subjects,harness=sha(__file__),
             scope="selected compatible calls on extracted declarations, including simple operator primitives"))


if __name__=="__main__":
    if "judge"in sys.argv:
        grade()
    else:
        predict()
