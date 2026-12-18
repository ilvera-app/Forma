"""Execute competing recoveries. Exact repair labels come only from observed outcomes."""
from __future__ import annotations

from collections import Counter
import itertools,random,time,sys
from pathlib import Path
from .outcomes import BASE,REPORT,successes
from forma import lab,repair,amend
from forma.paths import HOME,MODELS,read,key,digest,require,sha,seal,atomic,canonical

TRAIN=BASE/"restore"
ARCH=REPORT/"lessons"
METHODS=("learned_trace","structural_trace","random")
CAP=30


def pilots(part):
    for subject,regions in successes(part):
        work=[r for r in regions if r["exposed"]]
        rng=random.Random(int(key([part,subject["identity"],"repair"])[:8],16))
        rng.shuffle(work)
        for r in work[:2]:yield subject,r


def initial(subject,r):
    offered=[(x,y)for x,y in subject["rows"][:-1]]
    calls=[x for x,y in offered]
    exposed=[y for x,y in offered]
    seen=r["record"]
    require(seen["source"]==digest(r["source"].encode())and seen["input"]==key([x for x,y in subject["rows"]]),
            "Detached teacher")
    view=lab.Batch(seen["source"],seen["target"],calls,seen["observed"][:-1],
            dict(mode="trace",source=seen["source"],input=key(calls)))
    require(len(view.results)==len(calls)and not view.matched(exposed),"No observed error")
    return view,offered


def competing(subject,r):
    before,public=initial(subject,r)
    expected=[y for x,y in public]
    levels=lab.coverage(before,expected)
    target=subject["function"]
    bank,order,effort=repair.propose(r["source"],target,levels,repair.teacher(),maximum=96,methods=METHODS)
    rows=[]
    for group in itertools.zip_longest(*(order[k]for k in METHODS)):
        for tag in group:
            if tag and tag not in rows:
                rows.append(tag)
                if len(rows)>=CAP:return before,bank,rows
    return before,bank,rows


def compare(subject,r):
    before,bank,rows=competing(subject,r)
    prompt=subject["rows"]
    calls=[v for v,y in prompt]
    expected=[y for x,y in prompt]
    record=dict(workload=key([before.source,subject["identity"]]),offers=rows,rows=[],meter=[],complete=0,
                solution=0,answer=key(prompt),reverse_possible=any(v.source==subject["code"]for v in bank.values()))
    if not rows:return record
    programs=[bank[c].source for c in rows]
    outcomes,cost=lab.execute(programs,subject["function"],calls,mode="limited",maximum=780,expected=expected,size=30)
    confirm=[i for i,v in enumerate(outcomes)if v.matched(expected)]
    exact={}
    if confirm:
        extra,next_cost=lab.execute([programs[j]for j in confirm],subject["function"],calls,mode="exact",size=24)
        record["meter"].append(next_cost)
        exact=dict(zip(confirm,extra))
    record["meter"].append(cost)
    for i,tag in enumerate(rows):
        observed=outcomes[i]
        value=None
        if observed.results and any((v["ran"]and not lab.equal(v["value"],y))or(
                    not v["ran"]and v["error"]not in ("_Over","MemoryError","RecursionError"))
                         for v,y in zip(observed.results,expected)):
            value=False
        if i in exact and exact[i].results:
            value=exact[i].matched(expected)
        record["complete"]+=int(value is not None)
        record["solution"]+=int(value is True)
        record["rows"].append(dict(id=tag,y=value,response=observed.summary(),
                confirmation=exact[i].summary()if i in exact else None,
                recovered_original=programs[i]==subject["code"]))
    return record


def pins():
    return dict(adapter=sha(__file__),runtime=sha(lab.__file__),actions=sha(amend.__file__),
                selector=sha(repair.__file__),baseline=sha(MODELS/"denoise.npz"),
                metering=sha(HOME/"studies/outcomes.py"),cap=CAP,methods=list(METHODS))


def run(part,shard,n):
    require(part in ("fit","development")and 0<=shard<n,"Unknown part")
    fingerprint=pins()
    start=time.perf_counter()
    inventory={}
    stats=Counter()
    for i,(subject,r)in enumerate(pilots(part)):
        if i%n!=shard:continue
        uid=key([part,subject["identity"],r["action"]["id"]])
        file=TRAIN/part/(uid+".json")
        if not file.exists():
            paper=compare(subject,r)
            atomic(file,canonical(dict(paper,stamp=key(fingerprint))))
        study=read(file)
        require(study["stamp"]==key(fingerprint)and study["answer"]==key(subject["rows"]),"Changed task")
        stats["decisions"]+=1
        stats["measured"]+=study["complete"]
        stats["known"]+=int(study["solution"]>0)
        inventory[uid]=sha(file)
        if stats["decisions"]%40==1:print(part,shard,dict(stats),round(time.perf_counter()-start,1),flush=True)
    require(fingerprint==pins(),"Changed evidence producer")
    seal(ARCH/f"{part}-{shard}.json",dict(policy=fingerprint,files=inventory,counts=stats,n=n))
    print("sealed",part,shard,dict(stats),flush=True)


def episodes(part):
    lookup={}
    for i in range(12):
        paper=read(ARCH/f"{part}-{i}.json")
        require(paper["policy"]==pins()and not lookup.keys()&paper["files"].keys(),"Changed collection")
        lookup.update(paper["files"])
        if paper["n"]==i+1:break
    for subject,r in pilots(part):
        uid=key([part,subject["identity"],r["action"]["id"]])
        f=TRAIN/part/(uid+".json")
        require(sha(f)==lookup[uid],"Changed response")
        yield subject,r,read(f)


if __name__=="__main__":
    run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
