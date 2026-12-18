"""Learned hypothesis order for reciprocal hidden memories. Observations veto every proposal."""
from functools import lru_cache
import random,math
from . import reciprocal as original, intuition as it, aliases, latent, coordinates,dynamics as d
from .paths import read,require


@lru_cache(maxsize=2)
def parameters(shuffled=False):
    return read(it.POLICY.with_name("shape_shuffle.json" if shuffled else "shape.json"))["model"]


def rank(reader,mode):
    choices=original.options(reader,8)
    if mode=="order":return choices
    model=parameters(mode=="shuffle")
    cuts,rows=it.describe(reader)
    votes={c:it.vote(row,model) for c,row in zip(cuts,rows)}
    def cost(option):
        size,balance,pair,shapes=option
        nll=0.
        for c,sh in zip(pair,shapes):
            # Smooth unseen sizes. The learned order cannot rule them out by itself.
            p=votes[c].get(f"{sh[0]}-{sh[1]}",0.)
            nll-=math.log(p+.016)
        return nll+.27*size+.15*balance
    return sorted(choices,key=cost)


def search(raw,seed,mode="rank",trials=10):
    rng=random.Random(seed)
    scores=rank(raw,mode)
    attempts=0
    unknown=0
    prog=graph=None
    th=None
    try:
        for _,_,cuts,shape in scores:
            if attempts>=trials:break
            attempts+=1
            th=original.Pair(cuts,shape)
            while True:
                result=th.solve(raw.responses,limit=900)
                if not result:
                    unknown+=int(result is None)
                    break
                prog=result
                graph=original.compile_pair(prog)
                require(all(graph.forecast(x)==y for x,y in raw.responses.items()),"Inconsistent fit")
                if raw.cost==raw.budget:return graph,prog,attempts,unknown
                alternatives=[]
                for _ in range(4):
                    alt=th.alternative(prog)
                    if alt:
                        x=graph.difference(original.compile_pair(alt))
                        if x:alternatives.append(x)
                    else:break
                paths=[x+(a,) for x in graph.access.values()for a in range(3) if x+(a,) not in raw.responses]
                rng.shuffle(paths)
                paths+=sorted(set(alternatives),key=lambda p:(-len(p),p))
                while raw.cost<raw.budget:
                    x=paths.pop() if paths else tuple(rng.choices(range(3),k=rng.randint(6,11)))
                    if x in raw.responses:continue
                    if any(raw(x[:j])!=graph.forecast(x[:j]) for j in range(1,len(x)+1)):break
            th.s.delete()
            th=None
    except (coordinates.StopActions,d.Exhausted):pass
    finally:
        if th:th.s.delete()
    return graph,prog,attempts,unknown


def acquire(observe,source,preference,seed,*,budget=384,actions=2000,mode="rank",trials=10):
    require(mode in ("rank","order","shuffle"),"Unknown order")
    def checked(x):
        if raw.events+len(x)>actions:raise coordinates.StopActions
        y=d.effect(observe(x))
        require(y<4,"Unsupported observation")
        return y
    raw=d.Instrument(3,checked,source,budget)
    for x in it.PREFIX:raw(x)
    model,prog,attempts,unknown=search(raw,seed,mode,trials)
    bad=sum(not model or model.forecast(x)!=y for x,y in raw.responses.items())
    before=dict(model=model.pack() if model else None,conflicts=bad,cost=raw.cost,steps=raw.events)
    if bad and raw.cost<budget and raw.events<actions:
        fallback=aliases.Aliases(raw)
        try:fallback.investigate(seed)
        except (d.Exhausted,coordinates.StopActions):pass
        model=fallback.model
        prog=None
    conflicts=sum(not model or model.forecast(x)!=y for x,y in raw.responses.items())
    return latent.signed(dict(source=source,mode=mode,records=raw.transcript()["observations"],
            steps=raw.events,added=raw.cost,conflicts=conflicts,model=model.pack() if model else None,
            pair=prog,attempts=attempts,unknown=unknown,before=before))
