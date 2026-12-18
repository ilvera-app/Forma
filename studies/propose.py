"""Learn from behavior that was not visible when the proposal was constructed.

The main model already saw the fit partition. Programs, words and held behavior
used for this practice must all remain in that partition. No new supervision
is taken from development, past comparative assessments or the transfer test.
"""
from __future__ import annotations

import time
from collections import Counter
import itertools
from pathlib import Path
import random
import sys
import numpy as np

from .grounding import chunk,STORAGE
from forma.quality import inventory,descriptors,Grounding,readout
from forma.transfer import Library,phrase,latent,normalized,operation,axes
from forma.mind import Mind,Lesson
from forma.learn import fit,load_lessons,save_lessons
from forma.imagine import generalization,Situation
from forma.concepts import Term,execute,same
from forma.experience import tasks
from forma.paths import STATE,HOME,MODELS,read,key,sha,save,require
from forma.reason import interventions

OUTPUT=STATE/"grounding"
WEIGHT=MODELS/"generalize.npz"


def training_library(allowed):
    library=Library()
    take=np.array([r["ancestry"] in allowed for r in library.records])
    library.records=[r for r,use in zip(library.records,take)if use]
    library.data.update(words=library.data["words"][take],measurements=library.data["measurements"][take])
    ops=np.stack([operation(Term.read(r["relation"]))for r in library.records])
    values=library.data["measurements"]
    library.data.update(**axes(values,ops))
    library.embeddings=latent(values,library.data)
    library.words=normalized(library.data["words"]-library.data["words"].mean(0))
    library.raw=normalized((values-library.data["mean"])*library.data["inverse"])
    return library


def boards(part):
    require(part in ("fit","development"),"No other access")
    brain=Mind()
    subjects=[r for r in tasks()if r["split"]=="fit"and r["eligible"]]
    if part=="fit":
        models={i:(training_library({"mbpp/fit/"+str(r["id"])for r in subjects if chunk(r["group"])!=i}),
                   Grounding(path=STORAGE/f"outside-{i}.npz"))for i in range(4)}
    else:
        subjects=[r for r in tasks()if r["split"]==part and r["eligible"]]
        models={None:(Library(),Grounding())}
    with np.load(STORAGE/"input.npz",allow_pickle=False)as data:
        cached={k:v for k,v in zip(data["ids"],data["semantic"])}
    results=[]
    metrics=[]
    timed=time.monotonic()
    auxiliary=[]
    for j,s in enumerate(subjects):
        rng=random.Random("program."+str(s["id"]))
        lib,ground=models[chunk(s["group"]) if part=="fit" else None]
        v=cached[s["id"]]if s["id"]in cached else phrase(s["prompt"])
        prediction=ground.read(s["prompt"],v)
        visible=s["rows"][:2]
        later=s["rows"][2:]
        prefixes=[(visible,later)]
        if part=="fit":
            prefixes.append((s["rows"][-2:],s["rows"][:-2]))
            prefixes.append((s["rows"][1:2],[*s["rows"][:1],*s["rows"][2:]]))
        for index,(shown,checked) in enumerate(prefixes):
            sit=Situation(shown)
            recalled,reasons=lib.suggest(brain,sit,v,[])
            require(not any(q["source"]=="mbpp/fit/"+str(s["id"])for q in reasons),"Own answer was recalled")
            options=inventory(brain,sit,prediction,recalled=recalled,budget=320).matches
            if not options:
                continue
            base=generalization(brain,sit,options)
            x=descriptors(sit,options,prediction,base)
            # Outcomes are opened only after the situation, all plans and all measured features are fixed.
            answers=[execute(o.t,[r for r,y in checked]) for o in options]
            y=[int(v is not None and all(same(a,b) for a,(_,b)in zip(v,checked,strict=True)))for v in answers]
            source=f"rehearsal/{s['id']}/{index}"
            scale=1.0 if max(y)!=min(y) else .55
            results.append(Lesson("works",s["group"],x,y,source,scale))
            metadata=dict(id=s["id"],index=index,plans=[q.t.identity for q in options],original=base.p.tolist(),
                          cost=[float(np.log2(1+p.t.size))for p in options],
                          roles=[len(p.t.uses)/sit.input_n for p in options],
                          fit=[float(np.sign(q[34])*np.expm1(abs(q[34]))) for q in x])
            metrics.append(metadata)
            if part=="fit"and index==0 and len(options)>=3:
                # The teacher generates a practice world with a known mechanism.
                # It is labelled simulated. Real preference and quality evidence never use it.
                probes=interventions(sit,12)
                if len(probes)<4:
                    continue
                replies=[execute(o.t,probes) for o in options]
                known=[i for i,v0 in enumerate(replies)if v0 is not None]
                if not known:
                    continue
                chosen=rng.choice(sorted(known,key=lambda i:options[i].t.size)[:3])
                y0=[int(r0 is not None and all(same(a,b)for a,b in zip(r0,replies[chosen],strict=True)))for r0 in replies]
                if max(y0)>min(y0):
                    auxiliary.append(Lesson("works",s["group"],x.copy(),y0,f"imagined/{s['id']}",.24))
        if (j+1)%75==0:
            print(part,j+1,"observed",len(results),"practice",len(auxiliary),round(time.monotonic()-timed,1),flush=True)
    file=OUTPUT/f"{part}-quality.npz"
    save_lessons(file,results)
    if auxiliary:
        save_lessons(OUTPUT/f"{part}-simulated.npz",auxiliary)
    save(file.with_suffix(".json"),dict(count=len(subjects),actual=len(results),observations=metrics,
         sources=sha(file),simulated=len(auxiliary)))
    print("ready",part,len(results),sum(r.size for r in results),len(auxiliary),flush=True)


def train():
    lessons=load_lessons(OUTPUT/"fit-quality.npz")
    trials=load_lessons(OUTPUT/"fit-simulated.npz")
    validation=load_lessons(OUTPUT/"development-quality.npz")
    require(not {r.group for r in lessons+trials}&{r.group for r in validation},"Contaminated teacher")
    for mode,samples in [("measured",lessons),("imagination",lessons+trials)]:
        path=WEIGHT if mode=="measured"else WEIGHT.with_name("generalize-imagined.npz")
        m,stats=fit(samples,steps=400,batch=24,seed=3992,rate=.0012)
        m.save(path)
        doc=read(OUTPUT/"development-quality.json")
        methods=Counter()
        brier=[]
        when=[]
        for trial,meta in zip(validation,doc["observations"],strict=True):
            readout=m.read("works",trial.x)
            cost=np.array(meta["cost"])
            support=np.array(meta["roles"])*.2+.18*np.array(meta["fit"])-.17*cost
            candidates=dict(raw=readout.p,base=np.array(meta["original"]),size=-cost,
                      support=support,mixed=support+1.5*readout.p)
            for k,signal in candidates.items():
                methods[k]+=int(trial.y[np.argmax(signal)])
            methods["upper"]+=int(trial.y.max())
            brier.append(float(np.mean((readout.p-trial.y)**2)))
            when.append(dict(source=trial.source,truth=trial.y.tolist(),scores=readout.p.tolist()))
        summary=dict(mode=mode,stats=stats,sha256=sha(path),n=doc["count"],eligible=len(validation),
                   success=methods,brier=float(np.mean(brier)),examples=when)
        save(path.with_suffix(".json"),summary)
        print(mode,methods,summary["brier"],flush=True)


if __name__=="__main__":
    for job in sys.argv[1:]:
        if job=="train":
            train()
        else:
            boards(job)
