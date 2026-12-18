"""Refresh remaining legal allocations after each contradiction. Recover an unfactored model on failure."""
from . import reciprocal as original,coordinates,dynamics as d,latent,split_memory
from .projected_pair import Projected
from .paths import require
import random
from itertools import product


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
                agenda=todo+sorted(set(probes),key=lambda p:(-len(p),p))
                while reader.cost<reader.budget:
                    x=agenda.pop() if agenda else tuple(rng.choices(range(3),k=rng.randint(6,11)))
                    if x in reader.responses:continue
                    questions+=1
                    if any(reader(x[:j])!=graph.forecast(x[:j]) for j in range(1,len(x)+1)):break
            th.s.delete()
            th=None
    except (d.Exhausted,coordinates.StopActions):pass
    finally:
        if th:th.s.delete()
    return graph,dict(pair=prog,trials=tested,unknown=unknown,questions=questions,skipped=skipped)


def acquire(observe,source,preference,seed,*,budget=384,actions=2000,method="project",limit=1500):
    def checked(x):
        if raw.events+len(x)>actions:raise coordinates.StopActions
        return observe(x)
    raw=d.Instrument(3,checked,source,budget)
    m,stats=search(raw,seed,limit=limit)
    bad=sum(not m or m.forecast(x)!=y for x,y in raw.responses.items())
    before=dict(model=m.pack() if m else None,conflicts=bad,cost=raw.cost,steps=raw.events)
    if bad and method=="repair" and raw.cost<budget and raw.events<actions:
        learner=split_memory.Tree(raw)
        try:learner.investigate(seed,"contrast")
        except (d.Exhausted,coordinates.StopActions):pass
        m=learner.model
        stats.update(pair=None,splits=learner.splits)
    stats["before"]=before
    return latent.signed(dict(source=source,added=raw.cost,steps=raw.events,model=m.pack() if m else None,
                records=raw.transcript()["observations"],conflicts=sum(not m or m.forecast(x)!=y for x,y in raw.responses.items()),**stats))
