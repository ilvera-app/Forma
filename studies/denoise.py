"""Self-supervised code repair training. Deliberately separate corruptions from real bugs."""
from __future__ import annotations

import math
import random
from collections import Counter
import itertools
from pathlib import Path
import sys
import time
import numpy as np
from .teaching_source import OUT,REPORT,inputs
from forma import amend,learn
from forma.amend import Program,validate,functional_equal
from forma.paths import MODELS,read,sha,key,require,seal,save,atomic
from forma.mind import Mind,Lesson,pack
from forma.learn import fit,load_lessons,save_lessons

SEEDS=(433,9157,20107)


def alter(data,maximum):
    group=data["shape"]
    r=random.Random(int(group[:10],16)+2700)
    text=data["body"]
    original=Program(text)
    candidates=original.enumerate()
    # Corrupt across available local edit families. Never include a hint at the original position.
    actions={}
    for a in candidates:actions.setdefault(a.rule,[]).append(a)
    for k in actions:r.shuffle(actions[k])
    offered=[]
    kinds=sorted(actions)
    for _ in range(3):
        r.shuffle(kinds)
        for k in kinds:
            if actions[k]:offered.append(actions[k].pop())
    for c in offered[:18]:
        try:
            altered=validate(text,c)
            puzzle=Program(altered)
        except (ValueError,SyntaxError,RecursionError):continue
        proposed=puzzle.enumerate()
        right=[s for s in proposed if s.start==c.start and s.old==c.new and s.new==c.old]
        if not right:continue
        positive=right[0]
        if positive.apply(altered)!=text or functional_equal(text,altered):continue
        valid=[positive]
        r.shuffle(proposed)
        for s in proposed:
            if s.start==positive.start and s.new==positive.new and s.old==positive.old:continue
            if len(valid)>=maximum:break
            try:validate(altered,s)
            except ValueError:continue
            valid.append(s)
        if len(valid)<3:continue
        r.shuffle(valid)
        outcomes=[int(s is positive)for s in valid]
        require(sum(outcomes)==1 and validate(altered,positive)==text,"Bad teaching event")
        x=puzzle.matrix(valid)
        return Lesson("repair",group,x,outcomes,"mutation."+c.rule),dict(
            program=data["source"],signature=group,actual=c.identity,corrupted=key(altered),
            old=key(text),mechanism=c.rule,offered=len(proposed),retained=len(valid),
            short=[s.cost for s in valid],observed=outcomes.index(1),order=[s.identity[:12]for s in valid])


def corpus(part,projects):
    profile=read(REPORT/"sources.json")
    for record in profile["files"][part]:
        name=record["project"]
        if projects and name not in projects:continue
        start=time.perf_counter()
        rows=[]
        metadata=[]
        for i,(label,r)in enumerate(inputs(part,[name])):
            reply=alter(r,48 if part=="fit"else 192)
            if reply:
                lesson,info=reply
                rows.append(lesson)
                metadata.append(info)
        file=OUT/f"{name}.npz"
        save_lessons(file,rows)
        stats=dict(rows=len(rows),size=sum(r.size for r in rows),mechanisms=dict(Counter(r.source for r in rows)),
                   source=record["pin"],engine=sha(amend.__file__),hash=sha(file),script=sha(__file__))
        save(OUT/f"{name}.json",dict(info=stats,episodes=metadata))
        print(part,name,len(rows),stats["size"],round(time.perf_counter()-start,1),flush=True)


def samples(part):
    records=read(REPORT/"sources.json")["files"][part]
    rows=[]
    notes=[]
    summary=[]
    for r in records:
        name=r["project"]
        file=OUT/f"{name}.npz"
        record=read(OUT/f"{name}.json")
        note=record["info"]
        require(sha(file)==note["hash"] and sha(amend.__file__)==note["engine"]
                 and note["source"]==r["pin"]and sha(__file__)==note["script"],"Changed teaching data")
        block=load_lessons(file)
        rows.extend(block)
        notes.extend(record["episodes"])
        summary.append(note)
    require(len(rows)==len(set(r.group for r in rows))==len(notes),"Problem repeated")
    return rows,notes,summary


def train(seed):
    learneds=OUT/"candidate"
    data,_,records=samples("fit")
    before=time.perf_counter()
    model,stats=fit(data,seed=seed,steps=1450,batch=40,log=lambda d:print(seed,d,flush=True))
    file=learneds/f"denoise-{seed}.npz"
    pack(file,**model.w)
    stats.update(training=records,weights=sha(file),code=sha(learn.__file__),
                 source=sha(amend.__file__),script=sha(__file__),seconds=time.perf_counter()-before)
    save(file.with_suffix(".json"),stats)
    print("trained",seed,stats["seconds"],flush=True)


def assess():
    before,_,fit_sources=samples("fit")
    held,records,dev_sources=samples("development")
    require(not set(r.group for r in held)&set(r.group for r in before),"contamination")
    candidates={}
    for seed in SEEDS:
        path=OUT/"candidate"/f"denoise-{seed}.npz"
        info=read(path.with_suffix(".json"))
        require(sha(path)==info["weights"]and info["training"]==fit_sources
                and info["source"]==sha(amend.__file__),"Changed comparison")
        candidates[str(seed)]=Mind(path)
        # Production seed is fixed before scoring.
        if seed==SEEDS[0]:
            atomic(MODELS/"denoise.npz",path.read_bytes())
            save(MODELS/"denoise.json",info)
    by={}
    for r,info in zip(held,records,strict=True):
        vote={k:model.read("repair",r.x).logits for k,model in candidates.items()}
        vote.update(ensemble=np.mean(list(vote.values()),0),
                    simple=-np.asarray(info["short"]),random=np.arange(r.size))
        for name,value in vote.items():
            pos=int(info["observed"])
            ix=int(np.flatnonzero(np.argsort(-value,kind="stable")==pos)[0])
            by.setdefault(name,[]).append(ix+1)
    summary={}
    for k,rank in by.items():
        summary[k]={"mean_rank":float(np.mean(rank)),"mrr":float(np.mean(1./np.array(rank))),
                    **{str(j):sum(i<=j for i in rank)for j in (1,5,16,64)}}
        print(k,summary[k])
    save(REPORT/"development.json",dict(summary=summary,compared=len(held),fit=len(before),
             controls=dev_sources,fit_sources=fit_sources,ranks=by,code=sha(__file__),selected=SEEDS[0],
             explanation="generated single-edit errors on previously unused real functions"))


if __name__=="__main__":
    if sys.argv[1]=="corpus":corpus(sys.argv[2],sys.argv[3:])
    if sys.argv[1]=="train":train(int(sys.argv[2]))
    if sys.argv[1]=="assess":assess()
