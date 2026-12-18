"""Conditional computation. A failed factorization trial remains evidence for joint learning."""
import random
from . import coordinates as co,dynamics as d,grounded as g,coordination as c
from .paths import require,key


def acquire(observe,source,preference,seed,*,budget=384,actions=2000):
    require(budget>=120 and actions>=102 and 0<=preference<4,"Unsupported trial")
    def checked(x):
        if raw.events+len(x)>actions:raise co.StopActions
        y=d.effect(observe(x))
        require(y<4,"Unsupported sensor")
        return y
    raw=d.Instrument(3,checked,source,budget)
    enc,costs=co.basis(raw)
    view=d.Instrument(3,lambda x:enc[raw(x)],source,budget)
    view.responses={x:enc[y] for x,y in raw.responses.items()}
    student=d.Student(raw)
    model=None
    route="parts"
    stopped=False
    rng=random.Random(seed)
    coverage=set(),set()
    try:
        cap=budget//3
        while raw.cost<budget:
            parts=[c.fit(view,i,cap)[0] for i in (0,1)]
            if not all(parts):break
            candidate=g.combine(parts)
            if not candidate:break
            if any(candidate.forecast(x)!=y for x,y in view.responses.items()):
                continue
            model=d.Dynamics(tuple(enc.index(y) for y in candidate.output),candidate.transitions)
            # Sample distinct future contexts. Keep refutations when leaving this representation.
            while raw.cost<budget:
                path=c.explore(view,rng,coverage,depth=7)
                if path in view.responses:
                    path=tuple(rng.choices(range(3),k=13))
                    if path in view.responses:break
                if view(path)!=candidate.forecast(path):break
            if raw.cost>=cap:break
        if raw.cost<budget and (not model or any(model.forecast(x)!=y for x,y in raw.responses.items())):
            route="joint"
            student.learn(seed=seed)
    except co.StopActions:
        stopped=True
    if route=="joint":model=student.model
    bad=sum(not model or model.forecast(x)!=y for x,y in raw.responses.items())
    out=dict(source=source,mode="route",records=raw.transcript()["observations"],steps=raw.events,
            added=raw.cost,encoder=enc,costs=costs,route=route,conflicts=bad,
            model=model.pack() if model else None,stopped=stopped)
    return dict(out,digest=key(out))
