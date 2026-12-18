"""Can Forma plan the first edit without seeing one demonstration in this project?

The input is retrospective. The commit subject may give away the intended
operation. File, function and line assistance are explicitly differentiated.
"""
from __future__ import annotations

from collections import Counter
import sys
import time
import re
import warnings
import numpy as np
from .archive import cases
from .revisions import OUTPUT,SPLIT
from forma.initiate import Examples,broad,replacements
from forma.analogy import Edit,split
from forma.paths import STATE,HOME,MODELS,key,read,sha,seal,save,require
from forma.learn import fit,load_lessons,save_lessons
from forma.mind import Mind,Lesson

TARGET=OUTPUT/"first"
REPORT=HOME/"results"/"first-edit"
READER=MODELS/"propose.npz"
RECORDS=MODELS/"transformations.json"


def vocabulary():
    entries=[]
    for r,text,hidden in cases("fit",grader=True):
        line=text.splitlines()[r["line"]-1]
        entries.append(dict(old=line,new=hidden["reference"],path=r["file"],line=r["line"],
                            brief=r["request"],project=r["project"],source=r["source"],location=r["uid"]))
    save(RECORDS,dict(training=entries,inventory=sha(OUTPUT/"inventory.json")))
    return entries


def legal(candidate,text):
    try:
        changed=candidate.revise(text)
        if candidate.reverse().revise(changed)!=text:
            return False
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            compile(changed,candidate.path,"exec",dont_inherit=True)
        return True
    except (ValueError,SyntaxError,RecursionError,OverflowError,TypeError):
        return False


def prepare():
    rows=vocabulary()
    samples=[]
    counts=Counter()
    programs=0
    references={p:Examples([v for v in rows if v["project"]!=p])for p in SPLIT["fit"]}
    start=time.monotonic()
    for r,text,mark in cases("fit",grader=True):
        p=r["project"]
        subject=p+"/"+r["uid"]
        truth=mark["reference"]
        line=r["line"]
        for span in ("routine","file"):
            loc=(r["start"],r["end"])if span=="routine"else (1,None)
            ids,signals=broad(r["request"],text,*loc)
            if not len(ids):
                continue
            if len(ids)>196:
                # The same lexical shortlist is applied before learning and testing.
                keep=np.argsort(-signals[:,0],kind="stable")[:196]
                ids=[ids[i] for i in keep]
                signals=signals[keep]
            y=[int(k==line)for k in ids]
            if any(y):counts[span]+=1
            samples.append(Lesson("locate",subject,signals,y,span+"/"+r["uid"],1 if any(y)else .15))
        candidates,encoding=replacements(references[p],text,r["file"],line,r["request"])
        if candidates:
            y=[int(split(o.new)==split(truth))for o in candidates]
            counts["available"]+=int(any(y))
            counts["candidates"]+=len(y)
            samples.append(Lesson("repair",subject,encoding,y,"changed/"+r["uid"],1. if any(y)else .12))
        programs+=1
        if programs%200==0:
            print("trained from",programs,"contexts",counts,round(time.monotonic()-start,1),flush=True)
    save_lessons(TARGET/"experience.npz",samples)
    print("prepared",len(samples),counts,flush=True)
    save(TARGET/"experience.json",dict(pin=sha(TARGET/"experience.npz"),totals=counts,programs=programs,
                                     vocabulary=sha(RECORDS),excluded="same project during teaching"))


def fit_first():
    lessons=load_lessons(TARGET/"experience.npz")
    model,stats=fit(lessons,steps=920,batch=24,seed=17326)
    model.save(READER)
    save(READER.with_suffix(".json"),dict(training=stats,pin=sha(READER),source=sha(TARGET/"experience.npz")))
    print("reader ready",stats["first_loss"],stats["last_loss"],flush=True)


def order_lines(model,text,request,limits):
    ids,signals=broad(request,text,*limits)
    if not ids:
        return [],[]
    first=np.argsort(-signals[:,0],kind="stable")
    if len(ids)>196:
        signals=signals[first[:196]]
        ids=[ids[k]for k in first[:196]]
        first=np.arange(len(ids))
    model_result=model.read("locate",signals)
    return [ids[i]for i in model_result.order()[:5]],[ids[i]for i in first[:5]]


def guess(model,library,text,r,line):
    candidates,x=replacements(library,text,r["file"],line,r["request"])
    if not candidates:
        return [],[]
    scores=model.read("repair",x)
    selected=[]
    playable=[]
    used=set()
    for i in list(scores.order()[:12])+list(range(min(len(x),12))):
        i=int(i)
        if i not in used and legal(candidates[i],text):
            playable.append(i)
        used.add(i)
    for indices in (scores.order(),range(len(x))):
        selected.append([candidates[i].new for i in indices if i in playable][:5])
    return selected


def predict(part):
    record=read(RECORDS)
    require(not set(v["project"]for v in record["training"])&set(SPLIT[part]),"Project overlap")
    library=Examples(record["training"])
    model=Mind(READER)
    pins={f.name:sha(f)for f in (RECORDS,READER,HOME/"forma/analogy.py",HOME/"forma/initiate.py",
                         OUTPUT/"inventory.json",HOME/"studies/NEXT.md",HOME/"studies/first.py")}
    seal(REPORT/f"design-{part}.json",pins)
    rows=[]
    start=time.monotonic()
    for r,text in cases(part):
        prior=time.perf_counter()
        labels={}
        for span,args in (("file",(1,None)),("routine",(r["start"],r["end"]))):
            rank,lex=order_lines(model,text,r["request"],args)
            labels[span]=dict(learned=rank,lexical=lex)
        lines=[r["line"]]+[d0[0]for pair in labels.values() for d0 in pair.values()if d0]
        emitted={str(k):guess(model,library,text,r,k)for k in sorted(set(lines))}
        rows.append(dict(uid=r["uid"],source=r["source"],project=r["project"],locations=labels,
                         proposals=emitted,ms=(time.perf_counter()-prior)*1000))
        if len(rows)%50==0:
            print(part,len(rows),round(time.monotonic()-start,1),flush=True)
    save(TARGET/f"claims-{part}.json",rows)
    seal(REPORT/f"commit-{part}.json",dict(inputs=key(pins),submission=sha(TARGET/f"claims-{part}.json")))


def report(part):
    rows=read(TARGET/f"claims-{part}.json")
    require(sha(TARGET/f"claims-{part}.json")==read(REPORT/f"commit-{part}.json")["submission"],"Changed predictions")
    early={key([r["old"].strip(),r["new"].strip()]) for r in read(RECORDS)["training"]}
    scores=Counter()
    examples=[]
    for given,(t,text,target)in zip(rows,cases(part,grader=True),strict=True):
        require(t["uid"]==given["uid"],"Mismatched edit")
        line=t["line"]
        expected=target["reference"]
        labels=given["locations"]
        matched=target["cluster"]in early
        observations=dict()
        for scope,pair in labels.items():
            for strategy,ids in pair.items():
                observations[scope+"-"+strategy+"-first"]=int(line in ids[:1])
                observations[scope+"-"+strategy+"-five"]=int(line in ids)
        plans=given["proposals"][str(line)]
        for label,ideas in zip(("reader","prior"),plans):
            observations[label+"-proposed"]=int(bool(ideas))
            observations[label+"-exact"]=int(bool(ideas) and ideas[0]==expected)
            observations[label+"-first"]=int(bool(ideas) and split(ideas[0])==split(expected))
            observations[label+"-five"]=int(any(split(v)==split(expected)for v in ideas))
        observations["file-to-edit"]=observations["file-learned-first"]*observations["reader-first"]
        observations["function-to-edit"]=observations["routine-learned-first"]*observations["reader-first"]
        observations["historically-identical"]=int(matched)
        observations["unseen-first"]=observations["reader-first"]*int(not matched)
        scores.update(observations)
        examples.append(dict(uid=t["uid"],measures=observations))
    doc=dict(n=len(rows),scores=scores,rows=examples,timing_ms=np.percentile([r["ms"]for r in rows],[50,95]).tolist())
    save(REPORT/f"results-{part}.json",doc)
    print(part,len(rows),dict(scores),flush=True)


if __name__=="__main__":
    for job in sys.argv[1:]:
        if job=="prepare":
            prepare()
        elif job=="learn":
            fit_first()
        elif job.startswith("grade-"):
            report(job.split("-")[1])
        else:
            predict(job)
