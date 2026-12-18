"""What can be found with 1, 8 or 32 anonymous proposals on new generated data?"""
from __future__ import annotations

import itertools,random,time,sys
from collections import Counter
import numpy as np

from forma import targets
from forma.concepts import arg,same,canonical,Term,execute
from forma.meaning import index,signature
from forma.paths import read,key,digest,require,sha,seal,HOME
from .extract import BASE,RESULT,STUDY
from .teach_effect import generate

MODES="effects","types","frequency","random"
SOURCE=BASE/"effects.npz"


def samples(model):
    candidates=[(tag,int(i))for tag,ids in model.by_type.items()if len(ids)>=12 for i in ids]
    seed=random.Random(434661)
    seed.shuffle(candidates)
    used=set()
    for tag,i in candidates:
        if i in used:continue
        term=model.terms[i]
        rows=generate(tag[:-1],"retrieval-143-"+str(i),80)
        selected={}
        for row in rows:
            try:result=term.solve(row)
            except ValueError:continue
            selected[key(row)]=row,result
        if len(selected)<24:continue
        pairs=list(selected.values())
        trial,judge=pairs[:8],pairs[8:24]
        if len(set(canonical(y)for _,y in trial))<2:continue
        if signature([v for _,v in trial])!=tag[-1]or any(signature(c)!=a for a,c in zip(tag,zip(*(r for r,y in trial)))):continue
        order=list(range(len(tag)-1))
        seed.shuffle(order)
        moved=term.substitute([arg(order.index(j))for j in range(len(order))])
        def scramble(values):
            return [([x[k]for k in order],y)for x,y in values]
        used.add(i)
        yield dict(key=i,tag=tag,truth=moved.code,test=scramble(trial),later=scramble(judge))
        if len(used)>=600:return


def learn(model,rows,mode):
    x,y=zip(*rows)
    options=model.options(tuple(zip(*x)),y,mode,cap=32)
    found=[]
    first=None
    for j,(s,i,order) in enumerate(options):
        term=model.terms[i].substitute([arg(k)for k in order])
        found.append(term.identity)
        if first is not None:continue
        result=execute(term,x)
        if result is not None and all(same(v,w)for v,w in zip(result,y,strict=True)):
            first=dict(rank=j+1,term=term.code)
    return dict(order=found,selected=first)


def detect():
    model=index(SOURCE)
    roster=list(samples(model))
    order=seal(BASE/"panel.json",roster)
    observed=[]
    for item in roster:
        guesses={}
        rows=item["test"]
        for mode in MODES:guesses[mode]=learn(model,rows,mode)
        observed.append(dict(item=key(rows),guesses=guesses))
    record=dict(code=sha(__file__),weights=model.id,tasks=order,proposals=observed,contract=sha(STUDY))
    print(len(observed),seal(RESULT/"retrieval.json",record),flush=True)


def qualify():
    data=read(RESULT/"retrieval.json")
    require(data["code"]==sha(__file__)and data["weights"]==sha(SOURCE)and data["tasks"]==sha(BASE/"panel.json"),"Changed setup")
    scores={k:Counter()for k in MODES}
    ledger=[]
    unique={}
    for task,p in zip(read(BASE/"panel.json"),data["proposals"],strict=True):
        truth=Term.read(task["truth"])
        require(p["item"]==key(task["test"]),"Wrong task")
        rows,wanted=zip(*task["later"])
        seen=execute(truth,rows)
        require(seen and all(same(v,w)for v,w in zip(seen,wanted,strict=True)),"Misbound role")
        unique[truth.identity]=truth,rows,wanted
        grade={}
        for mode,attempt in p["guesses"].items():
            hits=attempt["order"]
            achieved=hits.index(truth.identity)+1 if truth.identity in hits else None
            candidate=attempt["selected"]
            grade[mode]=dict(identity=achieved)
            scores[mode]["n"]+=1
            if candidate:
                term=Term.read(candidate["term"])
                actual=execute(term,rows)
                valid=bool(actual)and all(same(v,w)for v,w in zip(actual,wanted,strict=True))
                grade[mode].update(rank=candidate["rank"],correct=valid)
                if actual:unique[term.identity,task["key"]]=term,rows,actual
            for b in (1,8,32):
                scores[mode][f"retrieved_{b}"]+=int(bool(achieved)and achieved<=b)
                scores[mode][f"tried_{b}"]+=int(bool(candidate)and candidate["rank"]<=b)
                scores[mode][f"solved_{b}"]+=int(bool(candidate)and candidate["rank"]<=b and valid)
        ledger.append(grade)
    printed=[]
    guest=targets.guest()
    items=list(unique.values())
    for i in range(0,len(items),48):
        part=items[i:i+48]
        units=[targets.Unit("f",tuple("x"+str(k)for k in range(len(rows[0]))),t,rows)for t,rows,expected in part]
        observed,report=guest.evaluate(units)
        for actual,(t,rows,expected)in zip(observed,part,strict=True):
            ok=bool(actual)and all(same(a,b)for a,b in zip(actual,expected,strict=True))
            printed.append(dict(term=t.identity,ok=ok,calls=len(rows),readout=report["output"]))
    output=dict(grade=scores,results=ledger,printed=printed,failed=sum(not q["ok"]for q in printed))
    print(scores,len(printed),output["failed"],seal(RESULT/"retrieval_score.json",output),flush=True)


if __name__=="__main__":
    {"detect":detect,"score":qualify}[sys.argv[1]]()
