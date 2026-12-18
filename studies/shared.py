from __future__ import annotations

import sys
import time
from pathlib import Path
import numpy as np
from forma.training import train
from forma.joint import Joint,QUESTIONS
from forma.mind import Mind,KINDS,Lesson,pack
from forma.paths import HOME,STATE,MODELS,key,sha,read,save,seal,require
from forma.learn import load_lessons
from forma.train import corpus

SEEDS=(1461,2281,5027)
MODES=("shared","separate","alone")
ROOT=MODELS/"trials/whole"
REPORT=HOME/"results/common"


def experience(part="fit"):
    items,receipts=corpus(part)
    banks={k:[r for r in items if r.kind==k]for k in KINDS}
    if part=="fit":
        extra=STATE/"chronicles/first/experience.npz"
        require(read(extra.with_suffix(".json"))["pin"]==sha(extra),"Changed edit examples")
        updates=load_lessons(extra)
        receipts["early"]=sha(extra)
        banks["site"]=[s for s in updates if s.kind=="locate"]
        banks["amend"]=[s for s in updates if s.kind=="repair"]
    else:
        from .archive import cases
        from forma.initiate import Examples,broad,replacements
        from forma.analogy import split
        library=Examples.load()
        banks["site"]=[]
        banks["amend"]=[]
        for r,text,mark in cases("development",grader=True):
            ids,x=broad(r["request"],text,r["start"],r["end"])
            if ids:
                banks["site"].append(Lesson("locate",r["uid"],x,[int(i==r["line"])for i in ids],r["file"]))
            candidates,x=replacements(library,text,r["file"],r["line"],r["request"])
            if candidates:
                y=[int(split(o.new)==split(mark["reference"]))for o in candidates]
                banks["amend"].append(Lesson("repair",r["uid"],x,y,r["file"]))
    for label,filename in (("follow",f"chronicles/analogies/relations/{part}.npz"),
                           ("survive",f"grounding/{part}-quality.npz")):
        path=STATE/filename
        banks[label]=load_lessons(path)
        receipts[label]=sha(path)
    return banks,receipts


def label(mode,seed):
    return mode+"-"+str(seed)


def experiment(mode,seeds):
    require(mode in MODES,"Unknown experiment")
    sample,receipts=experience()
    for seed in seeds:
        name=label(mode,seed)
        def log(v): print(name,v,flush=True)
        model,stats=train(sample,mode=mode,seed=seed,log=log)
        path=ROOT/f"{name}.npz"
        model.save(path)
        summary=dict(**stats,model=sha(path),inputs=receipts,implementation=sha(HOME/"forma/training.py"))
        save(REPORT/f"{name}.json",summary)
        print(name,summary["parameters"],summary["seconds"],flush=True)


def utility(model,dataset,core=False):
    report={}
    for k,data in dataset.items():
        name={"site":"locate","amend":"repair","follow":"repair","survive":"works"}.get(k,k)if core else k
        observations=[]
        for r in data:
            u=model.read(name,r.x)
            correct=float(r.y[u.order()[0]])
            possible=float(r.y.max())
            observations.append(dict(group=key(r.group),error=float(np.square(u.p-r.y).mean()),
                                     correct=correct,possible=possible))
        total=sum(v["possible"]for v in observations)
        report[k]=dict(instances=len(data),selectable=total,score=sum(t["correct"]for t in observations)/len(observations),
                    brier=float(np.mean([t["error"]for t in observations])))
    return report


def compare():
    validation,_=experience("development")
    results={}
    for seed in SEEDS:
        fingerprints=set()
        inputs=set()
        for mode in MODES:
            name=label(mode,seed)
            path=ROOT/f"{name}.npz"
            doc=read(REPORT/f"{name}.json")
            require(doc["model"]==sha(path),"Stale trial")
            inputs.add(key(doc["inputs"]))
            fingerprints.add(doc["schedule"])
            results[name]=utility(Joint(path),validation)
        require(len(fingerprints)==len(inputs)==1,"Unmatched control")
    results["old"]=utility(Mind(),validation,True)
    save(REPORT/"development.json",dict(comparisons=results,script=sha(__file__),contract=sha(HOME/"studies/COMMON.md")))
    for q in QUESTIONS:
        print(q,*[round(np.mean([results[label(mode,s)][q]["score"]for s in SEEDS]),3)for mode in MODES],
                 round(results["old"][q]["score"],3),flush=True)


if __name__=="__main__":
    if sys.argv[1]=="compare":
        compare()
    else:
        experiment(sys.argv[1],list(map(int,sys.argv[2:])) or SEEDS)
