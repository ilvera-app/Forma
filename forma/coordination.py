"""Competing explanations of one instrument. Coordination is experimental and read-only."""
import random

from . import agency, dynamics as d, grounded as g
from .contextual import LocalStudent
from .paths import key,require


def fit(reader,bit,cap,kind=LocalStudent):
    """Reuse *all* evidence. Additional table entries spend the shared measurement budget."""
    def value(y):
        return y if bit is None else (y>>bit)&1
    view=d.Instrument(reader.width,lambda x:value(reader(x)),reader.identity,cap)
    view.responses={x:value(y) for x,y in reader.responses.items()}
    student=kind(view)
    model=student.learn(method="stream")
    valid=model and not any(model.forecast(x)!=y for x,y in view.responses.items())
    return model if valid else None,student


def explore(reader,rng,coverage,depth=10):
    """Balance continuation coverage without knowing which future matters."""
    pool=[tuple(rng.choices(range(reader.width),k=depth)) for _ in range(12)]
    def score(x):
        return max((n for n in range(1,len(x)+1) if x[-n:] in suffixes),default=0)
    cache,suffixes=coverage
    if len(cache)!=len(reader.responses):
        for x in reader.responses.keys()-cache:
            suffixes.update(x[-n:] for n in range(1,min(len(x),depth)+1))
            cache.add(x)
    return min(pool,key=score)


def coordinate(reader,bits,preference,seed,*,live=False,allow_joint=True,memory=None):
    """Spend a bounded budget. No state labels, intervention outcomes or test targets supplied."""
    require(1<=bits<=8 and reader.width>1 and 0<=preference<2**bits,"Bad instrument")
    rng=random.Random(seed)
    person=agency.Character(memory)
    coverage=set(),set()
    decisions=[]
    model=None
    kind="parts"
    fits=[]
    start=reader.cost
    # Limit the speculative investment in separate explanations.
    cap=min(reader.budget,start+reader.budget//2) if allow_joint else reader.budget
    while reader.cost<reader.budget:
        if kind=="parts":
            fits=[]
            for i in range(bits):
                m,s=fit(reader,i,cap)
                fits.append((m,s))
            parts=[m for m,s in fits]
            candidate=g.combine(parts) if all(parts) else None
            if candidate and any(candidate.forecast(x)!=y for x,y in reader.responses.items()):
                continue
            if candidate is None:
                if not allow_joint:break
                kind="joint"
                decisions.append(dict(cost=reader.cost,why="separate models unresolved"))
                continue
        else:
            candidate,s=fit(reader,None,reader.budget)
            fits=[(candidate,s)]
            if candidate is None:break
        model=candidate

        # Intervene on a claimed outcome, then route the error back to the explanations.
        # A conflicting observation triggers refitting before any further use.
        while reader.cost<reader.budget:
            controls=person.control() if live else dict(exploration=.5,verify=.5)
            if rng.random()<controls["exploration"]:
                path=explore(reader,rng,coverage)
            else:
                paths=[next(s.challenges(2),None) for m,s in fits]
                paths=[x for x in paths if x is not None and x not in reader.responses]
                path=min(paths,key=lambda x:(model.forecast(x)!=preference,len(x))) if paths else explore(reader,rng,coverage)
            if path in reader.responses:
                path=tuple(rng.choices(range(reader.width),k=20))
                if path in reader.responses:break
            expected=model.forecast(path)
            y=reader(path)
            coverage[0].add(path)
            coverage[1].update(path[-n:] for n in range(1,len(path)+1))
            error=y!=expected
            person.feel(agency.Experience(min(1.,len(path)/12),float(error),1/(1+len(model)),
                        float(expected==preference),1.,float(not error),obstruction=float(error)))
            decisions.append(dict(cost=reader.cost,kind=kind,path=path,expected=expected,observed=y))
            for j,(_,s) in enumerate(fits):
                # challenges() uses membership only. Keep the corresponding sensor value.
                s.reader.responses[path]=y if kind=="joint" else (y>>j)&1
            if error:break
            if reader.cost>=cap:
                cap=reader.budget
        if reader.cost==reader.budget:break
        cap=max(cap,reader.cost)
    errors=sum(model is None or model.forecast(x)!=y for x,y in reader.responses.items())
    return model,dict(mode=kind,conflicts=errors,person=person.memory(),decisions=decisions,
             distinctions=[s.refuted for m,s in fits],added=reader.cost-start)
