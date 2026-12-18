from __future__ import annotations

import random
import itertools
from collections import Counter
import sys
import time

from . import role_score as prev, consequences as db
from .role_inputs import DEST
from forma import context,roles,dynamics
from forma.paths import read,key,digest,sha,seal,canonical,require,save,atomic

OUTPUT=DEST/"checks"
PROTOCOL=prev.PROTOCOL.with_name("ROLE_CHECK.md")


def pins():
    return dict(parent=prev.pins(),contract=sha(PROTOCOL),policy=sha(context.__file__),script=sha(__file__))


def transfer():
    pin=seal(OUTPUT/"profile.json",pins())
    data=read(DEST/"manifest.json")
    group={}
    for i,rec in enumerate(data["targets"]):
        p=prev.ROOT/"replay"/(rec["uid"]+".json")
        if not p.exists():
            import fnmatch
            from .futures import symbols,as_text
            alphabet=data["labels"]
            rng=random.Random(rec["seed"])
            order="".join(rng.sample(alphabet,len(alphabet)))
            given=symbols(rec["accepted"],order)
            def answer(seq):
                return int(fnmatch.fnmatchcase(as_text(seq,order),rec["pattern"]))
            before=time.perf_counter()
            observer=dynamics.Instrument(len(order),answer,rec["uid"],12000)
            learner=context.Context(observer)
            m=learner.learn([given],seed=rec["seed"])
            if m:
                idx=symbols(alphabet,order)
                m=dynamics.Dynamics(m.output,tuple(tuple(row[i]for i in idx)for row in m.transitions))
            vote=dict(cost=observer.cost,events=observer.events,ms=1000*(time.perf_counter()-before),
                 positive=sum(observer.responses.values()),model=m.pack()if m else None,
                 history=key(observer.transcript()),profile=learner.summary())
            atomic(p,canonical(dict(profile=pin,uid=rec["uid"],predictions=dict(two_sided=vote))))
        require(read(p)["profile"]==pin,"Changed experiment")
        group[rec["uid"]]=sha(p)
        if i%20==0:print("predictions",i+1,flush=True)
    seal(OUTPUT/"submitted.json",group)
    grades=[]
    for rec in data["targets"]:
        p=prev.ROOT/"replay"/(rec["uid"]+".json")
        require(group[rec["uid"]]==sha(p),"Changed submission")
        grades.append(prev.trial(rec,data["labels"],read(p)))
    stats=[r["scores"]["two_sided"]for r in grades]
    total=Counter()
    for r in stats:total.update(r["goals"])
    summary=dict(exact=sum(v["exact"]for v in stats),tasks=len(stats),goals=dict(total),
                    overfit=sum(not v["exact"] and not v["remaining"]for v in stats))
    save(OUTPUT/"replay.json",dict(version=pin,outcomes=grades,summary=summary))
    print("path review",summary,flush=True)


def retention():
    records=[]
    for version in db.VERSIONS:
        with db.sandbox(version)as (origin,test):
            for budget in (160,420,820,1400):
                batch=[]
                for seed in db.SEEDS:
                    s=context.Context(dynamics.Instrument(db.WIDTH,test,origin,budget))
                    m=s.learn(seed=seed)
                    held=db.rate(dynamics.judge_paths(db.WIDTH,256,excluded=s.reader.responses,
                                             seed=seed+200000),test)
                    batch.append(dict(correct=dynamics.evaluate(m,held)["matches"]if m else 0,cost=s.reader.cost,
                            exact=m is not None and db.close(version,test,m)["agrees"],discovered=s.inspections,
                            plan=m is not None and db.choice(m,test)["verified"]))
                record=dict(version=version,cap=budget,exact=sum(s["exact"]for s in batch),
                      plan=sum(s["plan"]for s in batch),correct=sum(s["correct"]for s in batch),seeds=batch)
                records.append(record)
                print(version,budget,record["exact"],record["plan"],flush=True)
    save(OUTPUT/"retention.json",dict(lock=pins(),controls=records))


def machines():
    rows=[]
    for count,seed in itertools.product((4,8,12),(301+17*j for j in range(32))):
        rng=random.Random(seed)
        width=rng.randint(5,14)
        k=rng.randint(2,width-1)
        labels=list(range(k))+rng.choices(range(k),k=width-k)
        rng.shuffle(labels)
        effects=[0,1]+rng.choices(range(2),k=count-2)
        table=[rng.choices(range(count),k=k)for i in range(count)]
        world=dynamics.Dynamics(tuple(effects),tuple(tuple(r[i]for i in labels)for r in table))
        methods={}
        for name,technique in (("normal",dynamics.Student),("roles",roles.Roles),("future",context.Context)):
            tool=dynamics.Instrument(width,world.forecast,world.identity,900)
            s=technique(tool)
            m=s.learn(seed=seed)
            difference=m.difference(world)if m else None
            methods[name]=dict(correct=m is not None and difference is None,
                     overfit=m is not None and difference is not None and s.summary()["remaining_conflicts"]==0,
                     calls=tool.cost,witness=difference)
        rows.append(dict(size=count,seed=seed,actual=len(world.access),world=world.identity,
                         width=width,nominal_roles=k,methods=methods))
    # A rare chain is deliberately outside the easy coverage of short contexts.
    for depth in (5,8,12):
        alphabet=6
        rng=random.Random(4496+depth)
        wanted=rng.choices(range(alphabet),k=depth)
        expected=dynamics.Dynamics(tuple([0]*depth+[1,0]),tuple(
             tuple(q+1 if q<depth and i==wanted[q]else depth+1 for i in range(alphabet))
             for q in range(depth+2)))
        methods={}
        for name,technique in (("normal",dynamics.Student),("roles",roles.Roles),("future",context.Context)):
            tool=dynamics.Instrument(alphabet,expected.forecast,expected.identity,900)
            s=technique(tool)
            m=s.learn(seed=depth)
            d=m.difference(expected)if m else None
            methods[name]=dict(correct=m is not None and d is None,
                     overfit=m is not None and d is not None and s.summary()["remaining_conflicts"]==0,
                     calls=tool.cost,witness=d)
        rows.append(dict(size=depth,chain=True,world=expected.identity,width=alphabet,methods=methods))
    summary={k:dict(n=len(rows),exact=sum(r["methods"][k]["correct"]for r in rows),
               overfit=sum(r["methods"][k]["overfit"]for r in rows))for k in methods}
    save(OUTPUT/"unfamiliar.json",dict(lock=pins(),summary=summary,details=rows))
    print(summary,flush=True)


if __name__=="__main__":
    for job in sys.argv[1:]:
        {"transfer":transfer,"retention":retention,"machines":machines}[job]()
