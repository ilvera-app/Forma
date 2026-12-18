"""Discover two binary coordinates of an arbitrary four-symbol observation alphabet."""
from itertools import product,combinations
from . import dynamics as d, grounded as g, coordination as c, agency
from .paths import require,key


def basis(reader):
    """Choose cuts whose observed consequences require few distinct rows.
    Each partition's sign is anchored to the reset output. No hidden states supplied.
    """
    prefixes=[p for n in range(3) for p in product(range(reader.width),repeat=n)]
    suffixes=[()]+[(a,) for a in range(reader.width)]
    rows=[[reader(x+t) for t in suffixes] for x in prefixes]
    anchor=rows[0][0]
    ranked=[]
    for pair in combinations([i for i in range(4) if i!=anchor],2):
        cut=tuple(int(i in pair) for i in range(4))
        signature=tuple(tuple(cut[y] for y in row) for row in rows)
        ranked.append((len(set(signature)),signature,cut))
    ranked.sort()
    encoder=[ranked[0][2][y]+2*ranked[1][2][y] for y in range(4)]
    require(sorted(encoder)==list(range(4)),"Lost observable information")
    return encoder,[row[0] for row in ranked]


class StopActions(Exception):pass


def acquire(observe,source,preference,seed,*,budget=384,actions=2000,mode="infer",prior=None):
    """Two independent ceilings. Every actual action is charged. Reader scope must be versioned."""
    require(mode in ("infer","fixed","original","live") and budget>=40 and actions>=102,
            "Unsupported experiment")
    prior=prior or {}
    require(not prior or (prior["source"]==source and prior["mode"]==mode and
            prior["digest"]==key({k:v for k,v in prior.items() if k!="digest"})),"Invalid prior")
    old=prior.get("records",[])
    def checked(x):
        if raw.events+len(x)>actions:raise StopActions
        y=d.effect(observe(x))
        require(y<4,"Expected a four-symbol interface")
        return y
    raw=d.Instrument(3,checked,source,len(old)+budget)
    raw.responses={d.word(x,3):d.effect(y) for x,y in old}
    require(len(raw.responses)==len(old),"Duplicate record")
    infer=mode in ("infer","live")
    encoder,costs=basis(raw) if infer else (list(range(4)),[])
    view=d.Instrument(3,lambda x:encoder[raw(x)],source,raw.budget)
    view.responses={x:encoder[y] for x,y in raw.responses.items()}
    student=d.Student(view)
    stopped=False
    details={}
    try:
        if mode=="original":
            student.learn(seed=seed)
        else:
            _,details=c.coordinate(view,2,encoder[preference],seed,live=mode=="live",
                                    memory=prior.get("person"))
    except StopActions:
        stopped=True
    # Fit only on the prefix available at the cutoff. Reconstruct the same representations
    # from scratch so a partial table can never masquerade as an achieved result.
    cap=view.cost
    if mode=="original":
        model=student.model
        route="whole"
    else:
        fits=[c.fit(view,i,cap)[0] for i in (0,1)]
        model=g.combine(fits) if all(fits) else None
        route="parts"
        if model is None:
            model,_=c.fit(view,None,cap)
            route="joint"
        if model:
            model=d.Dynamics(tuple(encoder.index(y) for y in model.output),model.transitions)
    require(view.cost==cap==raw.cost and raw.events<=actions,"Budget mismatch")
    bad=sum(not model or model.forecast(x)!=y for x,y in raw.responses.items())
    # Compute a reproducible surprise record from the earlier model against new evidence.
    old_model=d.Dynamics.restore(prior["model"]) if prior.get("model") else None
    contradicted=[x for x,y in raw.responses.items() if old_model and old_model.forecast(x)!=y]
    person=agency.Character(details.get("person",prior.get("person")))
    person.feel(agency.Experience(float(not old),float(bool(contradicted)),float(bool(bad)),1.,
                        1.,float(not bad),obstruction=float(bool(bad))))
    out=dict(source=source,mode=mode,records=raw.transcript()["observations"],steps=raw.events,
            added=raw.cost-len(old),encoder=encoder,costs=costs,route=route,conflicts=bad,
            model=model.pack() if model else None,stopped=stopped,person=person.memory(),
            refuted=contradicted[:1],parent=prior.get("digest"))
    return dict(out,digest=key(out))
