"""Replay a single historical example on a pre-change snapshot. No target-file shortlist."""
from __future__ import annotations

from collections import Counter,defaultdict
from pathlib import Path
import sys
import time
import numpy as np
from forma.analogy import Edit,propose,split,inspect,original,order,observations
from forma.paths import HOME,MODELS,STATE,key,sha,read,require,seal,save
from forma.mind import Mind,Lesson,pack
from forma.learn import fit,save_lessons,load_lessons
from .migrations import SUITE,data,source
from .source_cache import Cache

COLLECTION=SUITE/"relations"
MODEL=MODELS/"revision.npz"
REPORT=HOME/"results"/"migration"


def seed_of(t):
    m=t["example"]
    return Edit(m["old"],m["new"],t["observed_file"],m["line"],t["uid"])


def snapshot(t,start):
    seed=seed_of(t)
    files=start.files(t)
    proximity=""
    if seed.path in files:
        lines=start.text(files[seed.path]).splitlines()
        k=seed.line-1
        require(lines[k]==seed.old,"Demonstration does not belong to this version")
        proximity="\n".join(lines[max(0,k-2):k]+lines[k+1:k+3])
    return inspect(seed,start.snapshot(t),proximity=proximity)


def labels(t):
    lookup={(r["old"]["file"],r["old"]["line"]):r["later"]["reference"] for r in t["targets"]}
    require(len(lookup)==len(t["targets"]),"Ambiguous target")
    return lookup


def acquire(part,targets=None):
    cache=Cache()
    tasks=data(part)
    if targets:
        tasks=[t for t in tasks if t["project"]in targets]
    start=time.monotonic()
    size=0
    candidate=0
    for i,task in enumerate(tasks):
        dest=COLLECTION/part/task["uid"]
        path=dest/"rows.npz"
        file=dest/"record.json"
        if file.exists():
            rec=read(file)
            require(rec["task"]==key(task)and rec["features"]==sha(path)and
                    rec["method"]==sha(HOME/"forma/analogy.py"),"Stale proposals")
            continue
        t=time.perf_counter()
        proposals,x,info=snapshot(task,cache)
        used=time.perf_counter()-t
        if not len(x):
            x=np.zeros((0,176),dtype="f")
        pack(path,x=x)
        published=[dict(path=o.edit.path,index=o.edit.line,new=o.edit.new,
                         before=key(o.edit.old),prior=o.prior,method=o.route)for o in proposals]
        rec=dict(task=key(task),method=sha(HOME/"forma/analogy.py"),features=sha(path),options=published,
                 statistics=info,elapsed=used)
        save(file,rec)
        size+=info.get("chars",0)
        candidate+=len(x)
        if i%12==11:
            print(part,i+1,round(size/1e6,1),candidate,round(time.monotonic()-start,1),flush=True)
    cache.close()
    print(part,len(tasks),candidate,round(time.monotonic()-start,1),flush=True)


def options(part,task):
    path=COLLECTION/part/task["uid"]
    record=read(path/"record.json")
    f=path/"rows.npz"
    require(record["method"]==sha(HOME/"forma/analogy.py") and record["features"]==sha(f)
            and record["task"]==key(task),"Changed proposals")
    with np.load(f,allow_pickle=False)as datafile:
        x=datafile["x"]
    return record,x


def answers(part):
    return {t["uid"]:t for t in data(part,True)}


def teach(part):
    require(part in ("fit","development"),"Transfer cannot teach")
    references=answers(part)
    lessons=[]
    log=Counter()
    for task in data(part):
        group=task["uid"]
        record,x=options(part,task)
        actual=labels(references[group])
        log["targets"]+=len(actual)
        if not len(x):
            continue
        y=[int((r["path"],r["index"])in actual and
               split(r["new"])==split(actual[r["path"],r["index"]]))for r in record["options"]]
        lessons.append(Lesson("repair",group,x,y,"whole/"+group,.9 if any(y)else .22))
        log.update(whole=len(y),positive=sum(y),viable=int(any(y)))
        # Every changed file supplies an assisted example where only the file is known.
        for held in references[group]["targets"]:
            before=held["old"]
            file=before["file"]
            original=source(before)
            proposals,z,_=inspect(seed_of(task),[(file,original)],maximum=64)
            if not proposals:
                continue
            y=[int(p.edit.line==before["line"] and split(p.edit.new)==split(held["later"]["reference"]))
               for p in proposals]
            lessons.append(Lesson("repair",group,z,y,f"file/{group}/{key(file)}",.64 if any(y)else .16))
            log.update(assisted=len(y),hits=sum(y))
    print(part,dict(log),flush=True)
    save_lessons(COLLECTION/f"{part}.npz",lessons)
    save(COLLECTION/f"{part}.json",dict(log=log,checksum=sha(COLLECTION/f"{part}.npz"),
                            groups=len({s.group for s in lessons}),set=sha(SUITE/f"{part}.json")))
    return lessons


def train():
    training=teach("fit")
    validation=teach("development")
    require(not {v.group for v in training}&{v.group for v in validation},"Overlapping observations")
    for mode in ("local","shared"):
        m,stats=fit(training,batch=18,steps=400,seed=8601,architecture=mode)
        destination=MODEL if mode=="shared"else MODEL.with_name("revision-local.npz")
        m.save(destination)
        scores=[]
        for r in validation:
            q=m.read("repair",r.x,no_context=mode=="local")
            scores.append((r.y[q.order()[0]],r.y[0],r.y.max(),float(np.mean((q.p-r.y)**2))))
        summary=np.mean(scores,axis=0).tolist()
        save(destination.with_suffix(".json"),dict(stats=stats,development=summary,sha256=sha(destination)))
        print(mode,np.round(summary,4),flush=True)


if __name__=="__main__":
    for job in sys.argv[1:]:
        if job=="train":
            train()
        else:
            acquire(job)
