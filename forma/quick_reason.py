"""Learned routing with evidence-constrained search. See studies/INTUITION.md."""
import random
from functools import lru_cache
from itertools import product
from . import aliases,coordinates,dynamics as d,factored_memory as fm,hidden_signal,latent,intuition
from .paths import require,key


class BoundedSpace(fm.Space):
    """Prune only shapes that cannot encode a measured clique of different futures."""
    def __init__(self,cut,width,maximum,driver,solo,measurements,stats):
        super().__init__(cut,width,maximum,driver,solo)
        self.stats=stats
        lo=intuition.separate(measurements,cut,"solo" if solo or driver else "visible",driver)
        shapes=list(self.shapes)
        kept=[p for p in shapes if p[0]>=lo[0] and p[1]>=lo[1]]
        self.shapes=iter(kept)
        stats["pruned"]+=len(shapes)-len(kept)


@lru_cache(maxsize=1)
def shuffled():
    from .paths import read
    return read(intuition.POLICY.with_name("shuffled.json"))


def run(reader,seed,mode,maximum=9):
    rng=random.Random(seed)
    stats=dict(pruned=0,spaces=0,guesses=0,timeouts=0,questions=0)
    spaces={}
    graph=program=None
    guess=None
    decided=None
    def candidate(cut,driver=None,solo=False):
        identity=(driver.cut,driver.th.shape,tuple(driver.answer.items())) if driver else None
        name=(cut,identity,solo)
        if name not in spaces:
            stats["spaces"]+=1
            spaces[name]=BoundedSpace(cut,3,maximum,driver,solo,reader.responses,stats)
        s=spaces[name]
        return s if s.fit(reader.responses) else None

    def choose():
        if decided!="visible":
            for cut in source_order:
                driver=candidate(cut,solo=True)
                if driver:
                    for alt in target_order:
                        if alt==cut:continue
                        other=candidate(alt,driver)
                        if other:return [driver,other]
        pair=[]
        for cut in order:
            s=candidate(cut)
            if s:pair.append(s)
            if len(pair)==2:return pair
        return []

    def mismatch(x):
        for j in range(1,len(x)+1):
            t=x[:j]
            if graph.forecast(t)!=reader(t):return True
        return False

    try:
        for x in intuition.PREFIX:reader(x)
        order=fm.cuts(reader)
        source_order=target_order=order
        if mode not in ("pruned","general"):
            order,features=intuition.describe(reader)
            data=shuffled() if mode=="shuffle" else intuition.load_policy()
            guess=intuition.vote(sum(features,[]),data["route"])
            decided=max(guess,key=guess.get)
            if guess[decided]<.53:decided="search"
            if mode=="rank":
                scores={cut:intuition.vote(row,data['cuts']) for cut,row in zip(order,features)}
                source_order=sorted(order,key=lambda c:-scores[c]["source"])
                target_order=sorted(order,key=lambda c:-scores[c]["target"])
        if mode=="general":decided="general"
        while decided!="general":
            pair=choose()
            if not pair:break
            assignments=[s.answer for s in pair]
            graph=fm.compose(pair,assignments)
            require(all(graph.forecast(x)==y for x,y in reader.responses.items()),"Inconsistent composition")
            program=hidden_signal.program(pair)
            stats["guesses"]+=1
            if reader.cost==reader.budget:break
            questions=set()
            for i,s in enumerate(pair):
                for alt in s.th.alternatives(s.answer,limit=5)[1:]:
                    query=assignments.copy()
                    query[i]=alt
                    diff=graph.difference(fm.compose(pair,query))
                    if diff:questions.add(diff)
            stats["questions"]+=len(questions)
            if any(mismatch(x) for x in sorted(questions,key=lambda t:(len(t),t))):continue
            todo=[x+(a,) for x in graph.access.values()for a in range(3)
                    if x+(a,) not in reader.responses]
            rng.shuffle(todo)
            while reader.cost<reader.budget:
                x=todo.pop() if todo else tuple(rng.choices(range(3),k=rng.randint(6,11)))
                if x in reader.responses:continue
                if mismatch(x):break
    except (coordinates.StopActions,d.Exhausted):pass
    finally:
        for s in spaces.values():
            stats["timeouts"]+=s.timeout
            s.close()
    stats.update(decision=decided or "search",probabilities=guess)
    return graph,program,stats


def acquire(observe,source,preference,seed,*,budget=384,actions=2000,mode="student"):
    require(mode in ("student","pruned","rank","general","shuffle"),"Invalid router")
    def checked(x):
        if raw.events+len(x)>actions:raise coordinates.StopActions
        y=d.effect(observe(x))
        require(y<4,"Expected four symbols")
        return y
    raw=d.Instrument(3,checked,source,budget)
    model,program,stats=run(raw,seed,mode)
    method="signal"
    if (model is None or any(model.forecast(x)!=y for x,y in raw.responses.items())) and raw.cost<budget and raw.events<actions:
        method="aliases"
        fallback=aliases.Aliases(raw)
        try:fallback.investigate(seed)
        except (d.Exhausted,coordinates.StopActions):pass
        model=fallback.model
        program=None
    bad=sum(not model or model.forecast(x)!=y for x,y in raw.responses.items())
    return latent.signed(dict(source=source,mode=mode,records=raw.transcript()["observations"],
            steps=raw.events,added=raw.cost,conflicts=bad,model=model.pack() if model else None,
            program=program,method=method,statistics=stats))
