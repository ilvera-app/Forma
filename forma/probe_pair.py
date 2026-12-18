"""Refresh remaining legal allocations after each contradiction. Challenge predicted merges using separating continuations."""
from . import reciprocal as original,coordinates,dynamics as d,latent,split_memory
from .projected_pair import Projected
from .paths import require
import random
from itertools import product


def witnesses(graph,responses,rng):
    # Derive a separating suffix from the model for pairs of projected successors.
    access=graph.access
    incoming=[(r,x+(a,)) for q,x in access.items() for a,r in enumerate(graph.transitions[q])
              if x+(a,)!=access[r]]
    plans={}
    for q,r in product(access,repeat=2):
        if q>=r or graph.output[q]!=graph.output[r]:continue
        test=graph.difference(graph,q,r)
        if test:
            for z in (q,r):
                plans.setdefault(z,{})[test]=plans.setdefault(z,{}).get(test,0)+1
    queue=[]
    for q,x in incoming:
        known=sum(1 for suffix in plans.get(q,{}) if x+suffix in responses)
        for t,impact in plans.get(q,{}).items():
            if x+t not in responses:
                priority=impact/((1+known)*(1+len(t))*(1+len(x)))
                queue.append((priority,rng.random(),x+t))
    queue.sort(reverse=True)
    return [x for _,_,x in queue[:64]]


def search(reader,seed,*,max_side=8,max_trials=48,limit=1500):
    rng=random.Random(seed)
    th=None
    graph=prog=None
    tested=unknown=questions=skipped=0
    tried=set()
    try:
        for n in range(5):
            for x in product(range(3),repeat=n):reader(x)
        last=-1
        verified=0
        while tested<max_trials:
            if last!=reader.cost:
                stack=[(pair,shape) for _,_,pair,shape in reversed(original.options(reader,max_side))
                       if frozenset(zip(pair,shape)) not in tried]
                last=reader.cost
            if not stack:break
            cuts,shape=stack.pop()
            tried.add(frozenset(zip(cuts,shape)))
            th=Projected(cuts,shape)
            tested+=1
            while reader.cost<=reader.budget:
                guess=th.solve(reader.responses,limit=limit)
                if not guess:
                    unknown+=int(guess is None)
                    break
                verified=0
                prog=guess
                graph=original.compile_pair(prog)
                require(all(graph.forecast(x)==y for x,y in reader.responses.items()),"Invalid binding")
                if reader.cost==reader.budget:raise d.Exhausted("Budget")
                probes=[]
                for _ in range(4):
                    alt=th.alternative(guess)
                    if not alt:break
                    path=graph.difference(original.compile_pair(alt))
                    if path:probes.append(path)
                todo=[x+(a,) for x in graph.access.values()for a in range(3) if x+(a,) not in reader.responses]
                rng.shuffle(todo)
                suite=witnesses(graph,reader.responses,rng)
                agenda=suite[::-1]+todo+sorted(set(probes),key=lambda p:(-len(p),p))
                while reader.cost<reader.budget:
                    x=agenda.pop() if agenda else tuple(rng.choices(range(3),k=rng.randint(6,11)))
                    if x in reader.responses:continue
                    questions+=1
                    if any(reader(x[:j])!=graph.forecast(x[:j]) for j in range(1,len(x)+1)):break
                    verified+=1
            th.s.delete()
            th=None
    except (d.Exhausted,coordinates.StopActions):pass
    finally:
        if th:th.s.delete()
    return graph,dict(pair=prog,trials=tested,unknown=unknown,questions=questions,verified=verified,skipped=skipped)


def acquire(observe,source,preference,seed,*,budget=384,actions=2000,method="project",limit=1500):
    def checked(x):
        if raw.events+len(x)>actions:raise coordinates.StopActions
        return observe(x)
    raw=d.Instrument(3,checked,source,budget)
    m,stats=search(raw,seed,limit=limit)
    bad=sum(not m or m.forecast(x)!=y for x,y in raw.responses.items())
    before=dict(model=m.pack() if m else None,conflicts=bad,cost=raw.cost,steps=raw.events)
    if method=="gated" and stats['verified']<10:
        m=None
    stats["before"]=before
    return latent.signed(dict(source=source,added=raw.cost,steps=raw.events,model=m.pack() if m else None,
                records=raw.transcript()["observations"],conflicts=sum(not m or m.forecast(x)!=y for x,y in raw.responses.items()),**stats))
