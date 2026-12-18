"""Build the training history without touching deployment state or grader feedback."""
from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path
import ast
import json
import random
import time
import numpy as np

from .concepts import Term, same, kind, execute, local_changes, arg, literal, Outside
from .imagine import Situation, Point, Unobserved, moves, realize, rerank_features
from .python_edge import extract_example, functions
from .project import search_rows
from .paths import INTENT, HUMAN, MODELS, STATE, require, key, read, sha, save
from .mind import Lesson, squash
from .learn import save_lessons
from .inquiry import lessons as observations

GROUND=INTENT/"grounding/current"
TRAIN_REPOS={"django/django","sympy/sympy","sphinx-doc/sphinx","matplotlib/matplotlib",
             "scikit-learn/scikit-learn","astropy/astropy"}
DEV_REPOS={"pydata/xarray","pylint-dev/pylint"}


def territory(repo):
    if repo in TRAIN_REPOS:
        return "fit"
    if repo in DEV_REPOS:
        return "development"
    return "transfer"


def path_features(ident):
    folder=GROUND/"focus_data"/(ident+".npz")
    with np.load(folder,allow_pickle=False)as data:
        raw=np.hstack((data["core"][:,:58],data["extra"]))
        ids=data["ids"]
    path=GROUND/"indexes"/(ident+".npz")
    if not path.exists():
        path=GROUND/"unseen"/(ident+".npz")
    with np.load(path,allow_pickle=False) as data:
        paths=data["paths"][ids].tolist()
        baseline=data["features"][ids,17].copy()
    require(raw.shape==(len(ids),170),"Changed focus representation")
    return paths,search_rows(raw),baseline


def location(split):
    require(split in {"fit","development"},"Transfer is a separate process")
    for item in read(GROUND/"focus-grades.json"):
        repo=item["repo"]
        if territory(repo)!=split:
            continue
        paths,x,_=path_features(item["id"])
        target=[int(p in item["gold"])for p in paths]
        yield Lesson("locate",repo+"/"+item["id"],x,target,item["id"])


def tasks():
    """Split by named behavior, keeping complete duplicate public invocation tables together."""
    src=HUMAN/"raw/mbpp.jsonl"
    groups={}
    def root(name):
        while name in groups and groups[name]!=name:
            name=groups[name]
        return name
    owner={}
    tasks=[]
    for line in src.read_text("utf8").splitlines():
        task=json.loads(line)
        calls=[extract_example(t)for t in task["test_list"]]
        valid=[v for v in calls if v]
        names=set(v[0] for v in valid)
        name=min(names) if len(names)==1 else "unsupported-"+str(task["task_id"])
        public=[(a,b)for n,a,b in valid if n==name]
        eligible=bool(valid) and len(public)==len(calls) and len(public)>=3
        if eligible:
            try:
                Situation(public)
                eligible=len({key(r[0]) for r in public})>=3
            except (ValueError,TypeError):
                eligible=False
        if eligible:
            signature=key(sorted(key(v)for v in public))
            match=owner.setdefault(signature,name)
            if root(name)!=root(match):
                groups[root(name)]=root(match)
        tasks.append(dict(id=task["task_id"],name=name,prompt=task["text"],rows=public,
                          eligible=eligible,total=len(calls)))
    for t in tasks:
        alias=root(t["name"])
        k=int(key(["invocation.1",alias])[:8],16)%10
        t["split"]="fit" if k<6 else "development" if k<8 else "transfer"
        t["group"]=alias
    return tasks


def accepted(point, rows, goal):
    result=execute(point.t,rows)
    return int(result is not None and all(same(v,t) for v,t in zip(result,goal,strict=True)))


def subset(indices,labels,rng,n=36):
    if len(indices)<=n:
        return indices
    good=[i for i in indices if labels[i]]
    bad=[i for i in indices if not labels[i]]
    best=rng.sample(good,min(len(good),n//2))
    other=rng.sample(bad,min(len(bad),n-len(best)))
    hits=best+other
    rng.shuffle(hits)
    return hits


def boards(goal, pool, wanted, group, source, rng, factor):
    """Observe proposed effects on exactly the visible rows. Sample fixed-size alternatives."""
    specs=list(moves(pool))
    if len(specs)>920:
        specs=rng.sample(specs,920)
    if wanted and wanted not in specs:
        specs.append(wanted)
    evaluated=[realize(pool,s,goal.target) for s in specs]
    y=[float(bool(p and p.matches))for p in evaluated]
    if len(y)>1 and any(y) and min(y)<1:
        indices=subset(list(range(len(specs))),y,rng)
        x=goal.signals(pool,[specs[i]for i in indices])
        yield Lesson("compose",group,x,[y[i]for i in indices],source,factor)
    # A first glimpse can be a misleading match. Teach the difference from later behavior.
    short=Situation([(goal.rows[0],goal.target[0])])
    contenders=[p for p in evaluated if p and same(p.values[0],goal.target[0])]
    flags=[float(p.matches)for p in contenders]
    if any(flags) and min(flags)<1:
        ids=subset(list(range(len(flags))),flags,rng)
        views=[short.observe(contenders[j].t)for j in ids]
        x=rerank_features(short,views)
        yield Lesson("works",group,x,[flags[j]for j in ids],source+"/later",factor)
    wrong=[p for p in evaluated if p and p.t.uses and not p.matches]
    if wrong and any(y):
        # Start from an honestly failing generated proposal. No reference syntax goes into a row.
        start=rng.choice(wrong).t
        edits={q.identity:q for q in local_changes(start,[p.t for p in pool if not p.t.args]) if q.uses}
        paths=list(edits.values())
        if len(paths)>2:
            yy=[accepted(Unobserved(t),goal.rows,goal.target)for t in paths]
            ids=subset(list(range(len(paths))),yy,rng,40)
            x=rerank_features(goal,[Unobserved(paths[j])for j in ids],start)
            yield Lesson("repair",group,x,[yy[j]for j in ids],source+"/revision",factor*(1 if any(yy)else .18))
    # Predict agreement with a reference after a change from the same structural descriptors.
    # Only the historical behavior on these rows is the source of the supervision.
    if len(wrong)>2:
        base=rng.choice(wrong)
        task=Situation(list(zip(goal.rows,base.values)))
        alternatives=list(local_changes(base.t, [q.t for q in pool if not q.t.args]))[:64]
        if len(alternatives)>2:
            yy=[accepted(Unobserved(t),task.rows,task.target)for t in alternatives]
            x=rerank_features(task,[Unobserved(t)for t in alternatives],base.t)
            yield Lesson("preserve",group,x,yy,source+"/preservation",factor*.5)


def software(split):
    require(split in ("fit","development"),"Evaluation is separate")
    fitting={r["id"]:r for r in tasks() if r["eligible"]and r["split"]==split}
    bank={}
    for line in (HUMAN/"raw/mbpp.jsonl").read_text("utf8").splitlines():
        obj=json.loads(line)
        if obj["task_id"]in fitting:
            bank[obj["task_id"]]=obj["code"]
    for i,task in fitting.items():
        group="program/"+task["group"]
        rng=random.Random("goals.v1:"+str(i))
        source="mbpp/"+str(i)
        goal=Situation(task["rows"])
        points=[goal.observe(t) for t in goal.atoms()]
        yield from boards(goal,points,None,group,source+"/observed",rng,1.)
        parsed={f.name:f for f in functions(bank[i])}
        f=parsed.get(task["name"])
        used=set()
        if f and f.term and len(f.parameters)==goal.input_n:
            for term in f.term.parts():
                if not term.args or term.identity in used:
                    continue
                used.add(term.identity)
                if len(used)>6:
                    break
                values=execute(term,goal.rows)
                if not values:
                    continue
                local=Situation(list(zip(goal.rows,values)))
                atoms={t.identity:t for t in [*local.atoms(),*term.args]}
                pool=[p for t in atoms.values() if(p:=local.observe(t))]
                indexes={p.t.identity:j for j,p in enumerate(pool)}
                if not all(t.identity in indexes for t in term.args):
                    continue
                wanted=(term.name,tuple(indexes[t.identity]for t in term.args))
                yield from boards(local,pool,wanted,group,source+"/observed-structure/"+term.identity[:10],rng,.8)
        # World practice on the inputs only. Synthetic questions never qualify the system.
        options=list(moves(points))
        rng.shuffle(options)
        sampled=0
        base={p.fingerprint for p in points}
        for spec in options[:160]:
            p=realize(points,spec,goal.target)
            if not p or p.fingerprint in base or len(set(key(y) for y in p.values))==1:
                continue
            base.add(p.fingerprint)
            new=Situation(list(zip(goal.rows,p.values)))
            yield from boards(new,[new.observe(q.t)for q in points],spec,group,
                              source+"/simulated/"+str(sampled),rng,.5)
            sampled+=1
            if sampled>=4:
                break


SAMPLES=STATE/"samples"


def record(split,family,lessons,info):
    path=SAMPLES/f"{split}-{family}.npz"
    need=list(lessons)
    require(need,"No usable training sources")
    save_lessons(path,need)
    manifest=dict(family=family,split=split,sha256=sha(path),sources=info,
                  families=dict(Counter(r.kind for r in need)),groups=len({r.group for r in need}),
                  rows=sum(r.size for r in need),simulated=sum("/simulated/" in r.source for r in need))
    save(path.with_suffix(".json"),manifest)
    print(split,family,manifest["families"],manifest["rows"],flush=True)


def prepare(family,split):
    if family=="locate":
        record(split,family,location(split),dict(projects=sorted(TRAIN_REPOS if split=="fit" else DEV_REPOS),
                                               file=sha(GROUND/"focus-grades.json")))
    elif family=="behavior":
        subjects=tasks()
        save(SAMPLES/"tasks.json",[{"id":s["id"],"split":s["split"],"eligible":s["eligible"],
                                    "group":key(s["group"])}for s in subjects])
        record(split,family,software(split),dict(file=sha(HUMAN/"raw/mbpp.jsonl"),
                                      partition=sha(SAMPLES/"tasks.json")))
    elif family=="investigate":
        from .inquiry import SOURCE
        group="Chart" if split=="fit" else "Lang"
        record(split,family,observations(group,split),dict(project=group,
                                               file=sha(SOURCE/f"observations-{group}.json")))
    else:
        raise ValueError(family)


if __name__=="__main__":
    import sys
    for fold in ["fit","development"]:
        for name in sys.argv[1:] or ["locate","behavior","investigate"]:
            prepare(name,fold)
