"""Find real behavioral changes using separately sourced tests, never PR text or a target edit."""
from __future__ import annotations

from collections import Counter
import itertools
from pathlib import Path
import sys
import time

from .historical import HERE,DEST,REPOS,objects,files
from .workshop import project
from .damage import pack
from forma import lab,repair
from forma.contracts import project_function
from forma.paths import seal,sha,read,key,digest,require,canonical,save
from forma.sweep import REQUEST


def prior(t,kind):
    return []if not t[kind] else t[kind]["calls"]


def inputs(t):
    old,later=prior(t,"prior"),prior(t,"later")
    public={key(x):x for x,y in old+later}
    probes=list(repair.perturb(list(public.values()),limit=32))
    require(not set(public)&set(map(key,probes)),"Exposed example")
    return list(public.values()),probes


def subjects(name):
    with objects(name)as get:
        for t in read(HERE/name/"owners.json"):
            left,right=[project_function(get(t[k]).decode(),t["path"],t["target"])for k in ("before","after")]
            require(left.identity==t["original"] and right.identity==t["successor"],"Different projections")
            yield t,left,right


def compact(calls,batches):
    a,b=batches
    return [(x,y["value"],z["value"]) for x,y,z in zip(calls,a.results,b.results)if y["ran"]and z["ran"]]


def differs(x,y):
    # A mere Boolean/integer type disagreement is not a primary discrepancy.
    return not lab.equal(x,y) and x!=y


def qualify(t,previous,goal,calls,probes,replies):
    old,later=prior(t,"prior"),prior(t,"later")
    observed=compact(calls,replies)
    left={key(x):y for x,y,z in observed}
    right={key(x):z for x,y,z in observed}
    support=[]
    conflicting=[]
    for args,expected in old:
        mark=key(args)
        if mark in left and lab.equal(right[mark],expected):
            if lab.equal(left[mark],expected):support.append([args,expected])
            elif differs(left[mark],expected):conflicting.append([args,expected])
    additions=[]
    received={key(x)for x,y in old}
    for x,y in later:
        j=key(x)
        if j in received:continue
        if j in left and lab.equal(right[j],y) and differs(left[j],y):
            additions.append([x,y])
    history=None
    tag=None
    challenge=[]
    if conflicting and len(support)+len(conflicting)==len(old):
        history=old
        tag="earlier"
    elif additions:
        history=support+[additions[0]]
        tag="later"
    elif probes and old:
        # Keep future probes disjoint from any supplied reproducers.
        trial,_=lab.execute([previous.source,goal.source],t["target"],probes,
                       mode="limited",maximum=2000,size=2)
        differences=[r for r in compact(probes,trial) if differs(r[1],r[2])]
        if differences:
            x,y,z=differences[0]
            tag="generated"
            history=support+[[x,z]]
    if not history:return None
    questions=[y for y,z in history]
    wanted=[z for y,z in history]
    final,_=lab.execute([previous.source,goal.source],t["target"],questions,mode="exact",size=1)
    if not final[1].matched(wanted)or not final[0].results:return None
    if not any(r["ran"] and differs(r["value"],v) for r,v in zip(final[0].results,wanted)):return None
    present=set(map(key,questions))
    for x in calls+probes:
        if key(x) not in present:
            challenge.append(x)
            present.add(key(x))
    return dict(id=t["id"],group=tag,visible=history,queries=challenge,original=previous.source,
               target=t["target"],path=t["path"],seal=key([v.summary()for v in final]),change=t,
               successor=goal.source,control=[v.summary()for v in final])


def produce(name):
    clock=time.monotonic()
    report=Counter()
    all_tasks=list(subjects(name))
    candidates=[]
    observed={}
    # Batch ordinary published examples only. Recheck each selected difference separately.
    for i in range(0,len(all_tasks),8):
        batch=all_tasks[i:i+8]
        queue=[]
        for t,a,b in batch:
            given,_=inputs(t)
            queue.extend([(a.source,t["target"],given),(b.source,t["target"],given)])
        logs,stats=lab.group(queue)
        report["batches"]+=stats["batches"]
        for j,(t,a,b) in enumerate(batch):
            given,unused=inputs(t)
            replies=logs[2*j:2*j+2]
            report["pairs"]+=1
            if any(not v.results for v in replies):report["partly_unavailable"]+=1
            chosen=qualify(t,a,b,given,unused,replies)
            if chosen:
                report[chosen["group"]]+=1
                candidates.append(chosen)
        if i%24==0:print(name,i,report,flush=True)
    visible=[]
    reservation=[]
    for k,n in (("earlier",8),("later",40),("generated",40)):
        available=sorted([c for c in candidates if c["group"]==k],key=lambda t:t["id"])
        for c in available[:n]:
            tag=c["id"]
            metadata=c["change"]
            if k=="earlier":
                dest=HERE/name/"input"/tag
                state=project(name,files(name,metadata["parent"])[0])
                ref=pack(state,dest/"tasks.pack")
                seal(dest/"inputs.json",dict(name=name,commit=state.revision,data=ref,contract=REQUEST))
                visible.append(dict(id=tag,group=k,readout=ref))
            else:
                visible.append(dict(id=tag,group=k,text=c["original"],target=c["target"],public=c["visible"]))
            reservation.append(c)
    hidden=seal(HERE/name/"private/grading.json",reservation)
    offer=seal(HERE/name/"challenges.json",visible)
    result=dict(rules=sha(Path(__file__).with_name("HISTORICAL.md")),input=offer,
            score=hidden,counts=dict(report),generator=sha(__file__),eligible=len(reservation),
            seconds=round(time.monotonic()-clock,3),evidence=sha(HERE/name/"owners.json"))
    save(DEST/name/"selection.json",result)
    print(name,result,flush=True)


if __name__=="__main__":
    produce(sys.argv[1])
