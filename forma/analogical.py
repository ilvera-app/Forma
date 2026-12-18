"""Consolidate prior inferred machines under renaming of action and display alphabets.
No project IDs are used for matching. A candidate may be wrong even after passing every check.
"""
from itertools import permutations,product
from functools import lru_cache
import random,json,zlib
from . import intuition as it, dynamics as d,certified,latent,aliases,coordinates
from .paths import HOME,require,key,read,sha,seal

MEM=it.POLICY.with_name("transfer.json")


def normalize(values):
    index={}
    return [index.setdefault(x,len(index)) for x in values],list(index)


def learn():
    folder=HOME/"results/signal/confirmation"
    models={}
    index={}
    traces=read(folder/"lock.json")["archives"]
    for i,stamp in sorted(traces.items()):
        path=folder/f"{int(i):02}.z"
        require(sha(path)==stamp,"Changed historical evidence")
        k=json.loads(zlib.decompress(path.read_bytes()))["hybrid"]["packet"]
        if not k["model"] or k["conflicts"]:continue
        model=d.Dynamics.restore(k["model"])
        require(all(model.forecast(x)==y for x,y in k["records"]),"Invalid historical result")
        models[model.identity]=model.pack()
        for order in permutations(range(3)):
            seq,labels=normalize(model.forecast(tuple(order[a] for a in x)) for x in it.PREFIX)
            if len(labels)!=4:continue
            index.setdefault(key(seq),[]).append([model.identity,order,labels])
    return seal(MEM,dict(script=sha(__file__),traces=traces,index=index,models=models))


@lru_cache(maxsize=1)
def load():return read(MEM)


def identify(reader):
    seq,labels=normalize(reader(x) for x in it.PREFIX)
    memory=load()
    matches=memory["index"].get(key(seq),[])
    if not matches:return None
    candidate=None
    for identity,order,old in matches:
        graph=d.Dynamics.restore(memory["models"][identity])
        transform=dict(zip(old,labels))
        m=d.Dynamics(tuple(transform[y] for y in graph.output),
            tuple(tuple(row[j] for j in order) for row in graph.transitions))
        if candidate and m.difference(candidate) is not None:return None
        candidate=m
    return candidate


def acquire(observe,source,preference,seed,*,budget=384,actions=2000):
    ledger=[]
    def checked(x):
        if raw.events+len(x)>actions:raise coordinates.StopActions
        y=d.effect(observe(x))
        require(y<4,"Unexpected symbol")
        ledger.append([list(x),y])
        return y
    raw=d.Instrument(3,checked,source,budget)
    candidate=identify(raw)
    match=candidate is not None
    if candidate:
        # Force every predicted edge from a representative history, then explore longer routes.
        todo=[x+(a,) for x in candidate.access.values()for a in range(3)]
        todo+=d.judge_paths(3,40,excluded=raw.responses,seed=seed,shortest=7,longest=13)
        try:
            for x in todo:
                if raw(x)!=candidate.forecast(x):
                    candidate=None
                    break
        except (d.Exhausted,coordinates.StopActions):candidate=None
    strategy="recall"
    if candidate is None:
        strategy="search"
        # Restore prefix closure before invoking the factored learner. Charge every new response.
        try:
            for x in list(raw.responses):
                for i in range(len(x)):raw(x[:i])
        except (d.Exhausted,coordinates.StopActions):pass
        if raw.cost<budget and all(not x or x[:-1] in raw.responses for x in raw.responses):
            raw.responses=dict(sorted(raw.responses.items(),key=lambda t:(len(t[0]),t[0])))
            candidate,_,_=certified.run(raw,seed,"guard")
        if (not candidate or any(candidate.forecast(x)!=y for x,y in raw.responses.items())) and raw.cost<budget:
            solver=aliases.Aliases(raw)
            try:solver.investigate(seed)
            except (d.Exhausted,coordinates.StopActions):pass
            candidate=solver.model
    bad=sum(not candidate or candidate.forecast(x)!=y for x,y in raw.responses.items())
    return latent.signed(dict(source=source,mode="memory",match=match,method=strategy,
        added=raw.cost,steps=raw.events,model=candidate.pack() if candidate else None,
        records=ledger,conflicts=bad))


if __name__=="__main__":print(learn())
