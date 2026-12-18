"""Preserve original trial order and cap. Remove only candidates contradicted by required state counts."""
import random
from itertools import product
from . import reciprocal as original,coordinates,dynamics as d,latent,aliases
from .paths import require


def search(reader,seed,*,max_side=8,max_trials=48):
    rng=random.Random(seed)
    th=None
    graph=None
    prog=None
    tested=unknown=questions=skipped=0
    try:
        for n in range(5):
            for x in product(range(3),repeat=n):reader(x)
        initial=original.options(reader,max_side)[:max_trials]
        valid=None
        last=reader.cost
        for _,_,cuts,shape in initial:
            if reader.cost!=last:
                valid={(frozenset(zip(pair,shapes))) for _,_,pair,shapes in original.options(reader,max_side)}
                last=reader.cost
            if valid is not None and frozenset(zip(cuts,shape)) not in valid:
                skipped+=1
                continue
            th=original.Pair(cuts,shape)
            tested+=1
            while reader.cost<=reader.budget:
                guess=th.solve(reader.responses)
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


def acquire(observe,source,preference,seed,*,budget=384,actions=2000):
    def checked(x):
        if raw.events+len(x)>actions:raise coordinates.StopActions
        return observe(x)
    raw=d.Instrument(3,checked,source,budget)
    m,stats=search(raw,seed)
    return latent.signed(dict(source=source,added=raw.cost,steps=raw.events,model=m.pack() if m else None,
                records=raw.transcript()["observations"],conflicts=sum(not m or m.forecast(x)!=y for x,y in raw.responses.items()),**stats))
