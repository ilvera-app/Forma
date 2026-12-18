"""Cross-fit the change policy on human before/after programs. No execution."""
from __future__ import annotations

import ast
from collections import Counter
import math
import re
import sys
import time
import numpy as np

from forma import amend,learn,repair,natural,schema
from forma.mind import Lesson,pack
from forma.project import parse_python
from forma.paths import read,key,digest,require,sha,seal,save,canonical,HOME,MODELS,atomic
from .induction import FOLDS,SEEDS,learned,inputs,fold,scratch
from .public_data import SOURCE,REPORT

RAW_LIMIT=2500
SIZE=196
CLEAN=re.compile(r"[^\w+./<>*%&|^-]")


def build(source,experience):
    program=amend.Program(source,whole=True,cap=3000)
    program.enumerate(RAW_LIMIT)
    repair.operations(program)
    repair.bindings_from_values(program)
    program.actions=program.actions[:RAW_LIMIT]
    start,marks=experience.add(program)
    return program,start,marks


def tree(source):
    t=parse_python(source) if source else None
    if not t:return None
    try:return ast.dump(t)
    except (RecursionError,ValueError,TypeError):return None


def signature(text):
    # Training acceleration only. Missing a spelling variant can drop a fit label.
    tokens=CLEAN.sub("",text)
    return sum(map(ord,tokens)),len(tokens)


def positives(source,actions,after):
    target=tree(after)
    if not target or target==tree(source):return []
    x,m=signature(after)
    y,n=signature(source)
    indices=[]
    for i,c in enumerate(actions):
        u,z=signature(c.new)
        v,w=signature(c.old)
        if u-v==x-y and z-w==m-n and tree(c.apply(source))==target:indices.append(i)
    return indices


def sample(items,pos,estimate,tag):
    """Include competitors at the same site, hard negatives and a uniform remainder."""
    if len(items)<=SIZE:return np.arange(len(items))
    keep=set(pos)
    if len(keep)>SIZE//2:return None
    rng=np.random.default_rng(int(tag[:16],16))
    def take(order,count):
        for k in order:
            if k in keep:continue
            keep.add(int(k))
            count-=1
            if count<=0 or len(keep)>=SIZE:break
    take(np.argsort(-estimate.logits,kind="stable"),32)
    take(np.argsort([a.cost for a in items],kind="stable"),28)
    sites={(items[i].start,items[i].end)for i in pos}
    take(rng.permutation([i for i,a in enumerate(items)if(a.start,a.end)in sites]),24)
    if len(keep)<SIZE:take(rng.permutation(len(items)),SIZE-len(keep))
    return rng.permutation(sorted(keep))


def files(i):
    return SOURCE/"natural"/f"practice-{i}.npz",REPORT/f"practice-{i}.json"


def pins():
    return dict(script=sha(__file__),original=sha(MODELS/"denoise.npz"),observations=sha(natural.__file__),
                service=sha(repair.__file__),adapter=sha(amend.__file__),schema=sha(schema.__file__),
                learn=sha(learn.__file__),fit=sha(SOURCE/"fit.json"))


def collect(i):
    before=time.monotonic()
    require(i in range(FOLDS),"Outside fit")
    eligible=[r for r in inputs("fit")if fold(r)==i]
    permitted={r["cluster"]for r in inputs("fit")if fold(r)!=i}
    require(not permitted & {r["cluster"]for r in eligible},"Overlap")
    prior=repair.teacher()
    experience=learned(i)
    report=Counter()
    examples=[]
    for j,row in enumerate(eligible):
        source=row["source"]
        try:program,k,marks=build(source,experience)
        except (ValueError,TypeError,SyntaxError,RecursionError,OverflowError,UnicodeError,IndexError):
            report["unavailable"]+=1
            continue
        items=program.actions
        report.update(dict(raw=k,actions=len(items)))
        pos=positives(source,items,row["after"])
        if not pos:
            report["no_fit_label"]+=1
            continue
        if min(pos)<k:report["raw_reachable"]+=1
        report["reachable"]+=1
        x,estimate=experience.read(program,items,prior,marks)
        subset=sample(items,pos,estimate,row["id"])
        if subset is None or len(subset)<=len(pos):continue
        targets=np.zeros(len(items),dtype="f")
        targets[pos]=1.
        lesson=Lesson("repair",row["cluster"],x[subset],targets[subset],"observed."+items[pos[0]].rule)
        examples.append(lesson)
        if len(examples)%100==0:print("crossfit",i,j,len(examples),round(time.monotonic()-before,1),flush=True)
    file,info=files(i)
    learn.save_lessons(file,examples)
    stats=dict(fold=i,scheduled=len(eligible),count=len(examples),groups=len(set(t.group for t in examples)),
             alternatives=sum(r.size for r in examples),sources=dict(Counter(r.source for r in examples)),
             observed=report,corpus=sha(file),table=sha(scratch(i)),pins=pins())
    seal(info,stats)
    print("prepared",i,len(examples),dict(report),round(time.monotonic()-before,1),flush=True)


def train(seed):
    require(seed in SEEDS,"Unexpected initialization")
    start=time.monotonic()
    lessons=[]
    metadata=[]
    seen=set()
    for i in range(FOLDS):
        file,info=files(i)
        data=read(info)
        require(sha(file)==data["corpus"]and data["table"]==sha(scratch(i))and data["pins"]==pins(),"Retain the fit corpus")
        group=learn.load_lessons(file)
        ids={v.group for v in group}
        require(not ids & seen,"cross validation overlap")
        seen.update(ids)
        lessons.extend(group)
        metadata.append(sha(info))
    # Each problem contributes at most the square root of its number of events.
    counts=Counter(r.group for r in lessons)
    for r in lessons:r.scale=1./math.sqrt(counts[r.group])
    prior,stats=learn.fit(lessons,seed=seed,steps=920,batch=22,log=lambda d:print(seed,d,flush=True))
    file=SOURCE/"natural"/f"revision-{seed}.npz"
    pack(file,**prior.w)
    stats.update(practice=metadata,script=sha(__file__),weights=sha(file),grammar=sha(scratch(-1)),
                 decision="first seed fixed before any scoring",other=sha(MODELS/"denoise.npz"))
    seal(REPORT/f"revision-{seed}.json",stats)
    if seed==SEEDS[0]:
        dest=MODELS/"natural.npz"
        require(not dest.exists() or sha(dest)==sha(file),"Destination already in use")
        seal(MODELS/"natural.json",stats)
        if not dest.exists():atomic(dest,file.read_bytes())
    print("trained",seed,stats["decisions"],stats["alternatives"],round(time.monotonic()-start,1),flush=True)


if __name__=="__main__":
    {"collect":collect,"train":train}[sys.argv[1]](int(sys.argv[2]))
