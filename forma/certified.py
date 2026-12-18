"""Certify a learned shortcut or preserve the teacher's candidate order.
Every removed shape needs more distinct states than it contains. No sampled labels as proof.
"""
from functools import lru_cache
import random
from . import intuition as it, factored_memory as fm,hidden_signal,coordinates,dynamics as d,aliases,latent
from .paths import require


def bound(records,cut,mode,driver=None):
    """Distinguish prefixes using partial future signatures. Count a compatible clique only."""
    # Group by input contexts so comparisons never mix different hidden control signals.
    context={}
    hist={}
    for x,y in records.items():
        if driver:
            if x:
                p=x[:-1]
                context[x]=driver.answer[context[p],records[p],x[-1]]
            else:context[x]=0
        # Short witnesses suffice for a lower bound. Keep it cheap even on long traces.
        key=()
        for i in range(len(x)-1,max(-1,len(x)-5),-1):
            p=x[:i]
            if mode=="visible":key=(records[p],x[i],key)
            else:key=x[i:]
            hist.setdefault(p,{})[key]=cut[y]
    buckets={}
    for x,row in hist.items():
        bucket=(cut[records[x]],context[x] if driver else 0)
        buckets.setdefault(bucket,[]).append(row)
    result=[1,1]
    for (b,_),rows in buckets.items():
        # Maintain bit masks of earlier chosen rows contradicted by each observation.
        clique=0
        conflicts={}
        for row in sorted(rows,key=len,reverse=True):
            diff=0
            for t,y in row.items():
                diff|=conflicts.get((t,1-y),0)
                if diff==clique:break
            if diff!=clique:continue
            bit=clique+1
            for t,y in row.items():conflicts[t,y]=conflicts.get((t,y),0)|bit
            clique|=bit
        result[b]=max(result[b],clique.bit_count())
    return tuple(result)


class Space(fm.Space):
    def __init__(self,cut,width,maximum,driver,solo,stats,initial):
        super().__init__(cut,width,maximum,driver,solo)
        self.initial=initial
        self.stats=stats
        self.last=0

    def fit(self,records):
        while True:
            if self.th is None:
                if self.last!=len(records):
                    kind="solo" if self.solo or self.driver else "visible"
                    lo=self.initial or bound(records,self.cut,kind,self.driver)
                    self.initial=None
                    self.last=len(records)
                    shapes=list(self.shapes)
                    keep=[s for s in shapes if s[0]>=lo[0] and s[1]>=lo[1]]
                    self.shapes=iter(keep)
                    self.stats["pruned"]+=len(shapes)-len(keep)
                shape=next(self.shapes,None)
                if not shape:return False
                self.th=fm.Theory(self.cut,shape,self.width,self.driver,self.solo)
                self.stats["instantiated"]+=1
            answer=self.th.fit(records)
            if answer:
                self.answer=answer
                return True
            if answer is None:self.timeout+=1
            self.th.close()
            self.th=None

def run(reader,seed,mode,maximum=9):
    rng=random.Random(seed)
    proofs={}
    stats=dict(instantiated=0,pruned=0,spaces=0,guesses=0,timeouts=0,questions=0)
    spaces={}
    graph=program=None
    guess=None
    decided=None
    def candidate(cut,driver=None,solo=False):
        identity=(driver.cut,driver.th.shape,tuple(driver.answer.items())) if driver else None
        name=(cut,identity,solo)
        if name not in spaces:
            stats["spaces"]+=1
            spaces[name]=Space(cut,3,maximum,driver,solo,stats,proofs.get((cut,solo)) if not driver else None)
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
        for x in it.PREFIX:reader(x)
        order=fm.cuts(reader)
        source_order=target_order=order
        if mode=="guard":
            cuts,rows=it.describe(reader)
            guess=it.vote(sum(rows,[]),it.load_policy()["route"])
            predicted=max(guess,key=guess.get)
            stats["predicted"]=predicted
            # Reuse the witnesses already computed in the student's features.
            for c,row in zip(cuts,rows):
                proofs[c,True]=tuple(row[20:22])
                proofs[c,False]=tuple(row[23:25])
            if predicted in ("general","visible") and all(sum(proofs[c,True])>maximum for c in order):
                decided="visible"
                if predicted=="general" and sum(sum(proofs[c,False])<=maximum for c in order)<2:
                    decided="general"
        else:
            # Remove the student entirely for the deterministic proof-only control.
            decided="search"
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


def acquire(observe,source,preference,seed,*,budget=384,actions=2000,mode="guard"):
    require(mode in ("guard","proof"),"Invalid router")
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
