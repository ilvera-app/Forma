"""Select, simulate and refine changes in behavior. Never grade an unseen case here."""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product, islice
import math
import time

import numpy as np

from .concepts import (Term, OPS, arg, literal, kind, value, execute, apply, same, shape,
                       local_changes, Outside, KINDS, INT, BOOL, TEXT, ITEMS, REAL)
from .paths import canonical, digest, key, require
from .mind import features, normalized

ATOMS = (0,1,-1,2,""," ",False,True)
ORDER = {k:i for i,k in enumerate(OPS)}


def logsize(v):
    if type(v) in (str,list):
        return math.log1p(len(v))
    return math.copysign(math.log1p(abs(v)),v)


def similarity(a,b):
    if type(a) is not type(b):
        return 0.
    if same(a,b):
        return 1.
    if type(a) in (str,list):
        common=sum(1 for x,y in zip(a,b) if same(x,y))
        return .7*common/max(1,len(a),len(b))+.3/(1+abs(len(a)-len(b)))
    if type(a) is bool:
        return 0.
    return .8/(1+abs(float(a-b))/(1+abs(float(b))))


def relation(u,v):
    """Properties of a pair of observed effects. No identities or names."""
    if not u or not v:
        return (0.,)*12
    length=len(v)
    sim=eq=less=more=shared=samesign=bothseq=extent=sub=prefix=running=scale=0.
    for a,b in zip(u,v,strict=True):
        t=type(a)
        eq+=same(a,b)
        sim+=similarity(a,b)
        shared+=t is type(b)
        if t in (int,float) and type(b) in (int,float):
            less+=a<b
            more+=a>b
            samesign+=(a*b)>=0
            scale+=abs(logsize(a)-logsize(b))
            running+=abs(a-b)==1
        if t in (list,str):
            if type(b) is int:
                extent+=len(a)==b
            if type(b) is t:
                bothseq+=1
                extent+=len(a)==len(b)
                prefix+=same(a[:len(b)],b)
            if t is list or type(b) is str:
                sub+=b in a
    return tuple(float(x)/length for x in (eq,sim,shared,less,more,samesign,bothseq,extent,sub,prefix,running,scale))


def summary(seq):
    if not seq:
        return (0.,)*16
    n=len(seq)
    tags=Counter(kind(v) for v in seq)
    stats=[logsize(v) for v in seq]
    mu=sum(stats)/n
    return (*[tags[t]/n for t in KINDS],min(stats),max(stats),mu,
            math.sqrt(sum((s-mu)**2 for s in stats)/n),
            sum(not x for x in seq)/n,len({canonical(a)for a in seq})/n,
            sum(type(x) is int and x==1 for x in seq)/n,
            sum(type(x) is bool and x for x in seq)/n,
            sum(type(x) is int and x%2==0 for x in seq)/n,
            sum(type(x) is str and x.isalpha() for x in seq)/n,
            sum(type(x) is list and len(x)>1 for x in seq)/n)


class Situation:
    """A fixed goal with discriminating observations on the same input rows."""
    def __init__(self, examples):
        require(bool(examples) and len(examples)<=128,"Provide between one and 128 observations")
        rows=[tuple(value(x) for x in args) for args,_ in examples]
        target=[value(wanted) for _,wanted in examples]
        require(0<len(rows[0])<=12 and all(len(r)==len(rows[0])for r in rows),"Input roles differ")
        seen={}
        for row,y in zip(rows,target):
            k=canonical(row)
            require(k not in seen or same(seen[k],y),"Conflicting observations for one invocation")
            seen[k]=y
        self.rows=tuple(rows)
        self.target=tuple(target)
        self.input_n=len(rows[0])
        self.columns=tuple(zip(*rows))
        self.output_kind=shape(self.target)
        self.view=summary(self.target)
        self.source=key([self.rows,self.target])
        self.records={}

    def observe(self,t):
        i=t.identity
        if i not in self.records:
            z=execute(t,self.rows)
            if z is None:
                self.records[i]=None
            else:
                self.records[i]=Point(t,z,self.target)
        return self.records[i]

    def atoms(self,source=None):
        seeds=[arg(i) for i in range(self.input_n)]+[literal(c) for c in ATOMS]
        if source:
            seeds.extend(list(source.parts())[:80])
        return list({v.identity:v for v in seeds}.values())

    def signals(self, points, specs):
        """Learn which action will make progress before seeing its result."""
        x=np.zeros((len(specs),176),dtype="f")
        x[:,0:16]=self.view
        x[:,16]=math.log1p(len(self.rows))
        x[:,17]=self.input_n
        cached={}
        for i,(name,indices) in enumerate(specs):
            a=points[indices[0]]
            b=points[indices[1]] if len(indices)>1 else None
            x[i,18:34]=a.summary
            x[i,34:46]=a.goal
            if b is not None:
                x[i,46:62]=b.summary
                x[i,62:74]=b.goal
                k=indices[:2]
                if k not in cached:
                    cached[k]=relation(a.values,b.values)
                x[i,74:86]=cached[k]
            x[i,86:92]=(a.t.size, a.t.depth,len(a.t.uses),b.t.size if b else 0,
                        len(b.t.uses)if b else 0,len(indices))
            x[i,92+ORDER[name]]=1.
            x[i,136]=int(a.t.name=="literal")
            x[i,137]=int(b is not None and b.t.name=="literal")
            x[i,138]=int(b is not None and b.t.identity==a.t.identity)
            x[i,139]=len(set().union(*(points[k].t.uses for k in indices)))/self.input_n
            if len(indices)==3:
                x[i,140:152]=points[indices[2]].goal
            # The predicted outcome type is a prior. The evaluator checks the actual result.
            x[i,152]=float(OPS[name].output(tuple(points[k].type for k in indices))==self.output_kind)
        return x


class Point:
    __slots__=("t","values","type","summary","goal","fingerprint","probability","route","latent")
    def __init__(self,t,values,target):
        self.t,self.values=t,values
        self.type=shape(values)
        self.summary=summary(values)
        self.goal=relation(values,target)
        self.fingerprint=digest(canonical(values))
        self.probability=.5
        self.route="input"
        self.latent=None

    @property
    def matches(self):
        return self.goal[0]==1.

    def outline(self):
        return dict(id=self.t.identity,concept=self.t.code,size=self.t.size,depth=self.t.depth,
                    roles=sorted(self.t.uses),route=self.route,forecast=self.probability,
                    exact_on_support=self.matches,fraction=self.goal[0],effect=self.fingerprint)


def moves(points, size_limit=18):
    """State transitions are generic. Names, benchmarks and intent keywords never select them."""
    types=[p.type for p in points]
    for name,fn in OPS.items():
        feasible=[[i for i,t in enumerate(types)if t in allowed]for allowed in fn.inputs]
        if not all(feasible):
            continue
        if fn.arity==3:
            # Bound fan out, with distinct options for each retained predicate.
            feasible=[feasible[0][:5],feasible[1][:10],feasible[2][:10]]
        for ix in product(*feasible):
            if fn.symmetric and ix[0]>ix[1]:
                continue
            if fn.aligned and types[ix[0]]!=types[ix[1]]:
                continue
            if fn.arity==3 and (ix[1]==ix[2] or types[ix[1]]!=types[ix[2]]):
                continue
            if sum(points[i].t.size for i in ix)+1>size_limit:
                continue
            if not any(points[i].t.uses for i in ix):
                continue
            yield name,ix


def realize(points, spec, target):
    name,ix=spec
    links=[points[j]for j in ix]
    try:
        table=tuple(apply(name,row) for row in zip(*(q.values for q in links),strict=True))
    except Outside:
        return None
    t=Term(name,tuple(p.t for p in links))
    return Point(t,table,target)


@dataclass(frozen=True)
class Unobserved:
    t: Term
    probability: float = .5
    goal: tuple = (0.,)*12


def rerank_features(situation, items, source=None):
    """Rank matches during reflection using only observations visible to the proposer."""
    vectors=[]
    for p in items:
        t=p.t
        v=np.zeros(176,dtype="f")
        v[:16]=situation.view
        v[16:25]=(len(situation.rows),situation.input_n,t.size,t.depth,len(t.uses),
             len(t.uses)/situation.input_n,p.probability,p.goal[0],p.goal[1])
        seq=list(t.parts())
        literals=[c for c in seq if c.name=="literal"]
        v[25:32]=(len(literals),len(set(k.identity for k in seq)),len(set(k.name for k in seq)),
                  sum(k.name=="choose" for k in seq),sum(k.name=="input" for k in seq),
                  max([0.]+[abs(logsize(k.atom)) for k in literals]),float(bool(source)))
        if source:
            other={n.identity for n in source.parts()}
            v[32:36]=(sum(k.identity in other for k in seq)/len(seq),
                       abs(source.size-t.size),len(t.uses&source.uses),t.name==source.name)
        for q in seq:
            if q.name in ORDER:
                v[92+ORDER[q.name]]+=1./len(seq)
                if q is t:
                    v[44+ORDER[q.name]]=1.
        for j,c in enumerate(situation.columns[:3]):
            v[136+12*j:148+12*j]=relation(c,situation.target)
        vectors.append(v)
    return np.array(vectors)


@dataclass
class Search:
    matches: list
    alternatives: list
    rounds: list
    evaluated: int
    offered: int
    reason: str
    concepts: int


def diversity(p, chosen):
    if not chosen:
        return 1.
    bag={t.name for t in p.t.parts()}
    return min(1-len(bag&q)/len(bag|q) for q in chosen)


def generalization(mind,situation,winning):
    """Match the training information boundary. Forecast from one example at a time.

    All candidates passed every visible example. A composition score and real
    revision metadata were unavailable at training. Do not feed either here.
    """
    from .mind import Reading
    forecasts=[]
    for row,y in list(zip(situation.rows,situation.target))[:5]:
        one=Situation([(row,y)])
        points=[one.observe(p.t) for p in winning]
        x=rerank_features(one,points)
        forecasts.append(mind.read("works",x))
    return Reading(*(np.mean([getattr(q,k)for q in forecasts],axis=0)
                     for k in ("p","latent","logits")))


def order_matches(mind, situation, winning, source=None, method="shared"):
    if not winning:
        return []
    prediction=generalization(mind,situation,winning)
    for i,p in enumerate(winning):
        p.latent=prediction.latent[i]
    if method=="literal":
        return sorted(winning,key=lambda q:(q.t.size,q.t.identity))
    # Keep small explanations reachable even when their predicted score is low.
    compact=sorted(winning,key=lambda q:(q.t.size,q.t.depth,q.t.identity))
    ranked={}
    for k,i in enumerate(prediction.order()):
        ranked[winning[i].t.identity]=winning[i]
        ranked[compact[k].t.identity]=compact[k]
    return list(ranked.values())


def propose(mind, situation, source=None, remembered=(), *, budget=320, depth=4, width=17,
            method="shared", seed=673, curiosity=.5, deadline=None, max_matches=12, observations=None):
    require(1<=budget<=10000 and 1<=depth<=8 and 3<=width<=32,"Invalid planning budget")
    rng=np.random.default_rng(seed)
    trace=[]
    won={}
    points={}
    considered=set()
    offered=evaluated=0
    history=0
    clock=lambda: deadline is not None and time.monotonic()>deadline
    def retain(p):
        if not p:
            return
        if p.matches:
            won.setdefault(p.t.identity,p)
        prev=points.get(p.fingerprint)
        if prev is None or prev.t.size>p.t.size:
            points[p.fingerprint]=p

    atoms=situation.atoms(source)
    raw=[t for t in atoms if t.name in {"input","literal"}]
    for t in atoms:
        p=situation.observe(t)
        if p and t.args:
            p.route="existing relation"
        retain(p)
    # Recall pays the same exact check as another new proposal. Never trust a cached result.
    prior=[]
    if method!="no_memory":
        for recipe in remembered:
            try:
                t=Term.read(recipe)
                if t.uses and t.uses.issubset(range(situation.input_n)):
                    prior.append(t)
            except (TypeError,ValueError,KeyError,IndexError):
                continue
    for t in prior[:min(12,budget//5)]:
        if clock():
            break
        p=situation.observe(t)
        if p:
            p.route="recalled relation"
            history+=1
        retain(p)
        evaluated+=1
        offered+=1
    # Reconsider the structure we observed. This is a small portion of the total proposal budget.
    if source and method!="no_edit":
        edits={}
        for t in local_changes(source,raw):
            if t.size<=48 and t.uses:
                edits[t.identity]=t
        proposals=list(edits.values())
        offered+=len(proposals)
        permitted=min(budget//4,len(proposals))
        if permitted>0:
            hypotheses=[Unobserved(t) for t in proposals]
            vec=rerank_features(situation,hypotheses,source)
            scores=mind.read("repair",vec)
            order=(rng.permutation(len(proposals)) if method=="random" else
                   np.arange(len(proposals)) if method=="literal" else scores.order())
            for i in order[:permitted]:
                if clock():
                    break
                t=proposals[i]
                considered.add(t.identity)
                p=situation.observe(t)
                if p:
                    p.route="revision"
                    p.probability=float(scores.p[i])
                retain(p)
                evaluated+=1
            trace.append(dict(step=0,mode="revision",offered=len(proposals),used=evaluated-history,
                              distinct=len(points),matched=len(won)))
    old=set()
    for step in range(1,depth+1):
        if evaluated>=budget or clock() or len(won)>=max_matches:
            break
        ranking=sorted(points.values(),key=lambda p:(-p.goal[0],-p.goal[1],-p.probability,p.t.size,p.t.identity))
        fixed=[p for p in ranking if p.t.name=="input"]
        constants=[p for p in ranking if p.t.name=="literal"]
        learned=[p for p in ranking if p.t.args]
        frontier=[]
        used=set()
        def add(p):
            if len(frontier)<width and p.fingerprint not in used:
                frontier.append(p)
                used.add(p.fingerprint)
        for p in fixed:
            add(p)
        for p in learned[:max(2,width//3)]:
            add(p)
        for p in constants[:6]:
            add(p)
        groups=set()
        for p in learned:
            if p.t.name not in groups:
                add(p)
                groups.add(p.t.name)
        for p in ranking:
            add(p)
        specs=[]
        for name,indices in moves(frontier):
            signature=(name,tuple(frontier[j].t.identity for j in indices))
            if signature not in old:
                old.add(signature)
                specs.append((name,indices))
        if not specs:
            break
        signals=situation.signals(frontier,specs)
        model=mind.read("compose",signals,no_context=method=="local")
        offered+=len(specs)
        remaining=budget-evaluated
        allowance=min(remaining,math.ceil(remaining/(depth-step+1)))
        if method=="random":
            order=rng.permutation(len(specs))
        elif method=="literal":
            order=np.argsort(np.sum(signals[:,[86,89]],1),kind="stable")
        else:
            order=model.order()
            # Take an uncertainty sample from a different kind of explanation.
            explore=min(allowance//3,int(allowance*.22*curiosity))
            take=max(1,allowance-explore)
            selected=order[:take].tolist()
            diverse={specs[j][0] for j in selected}
            for j in order[take:]:
                if len(selected)>=allowance:
                    break
                if specs[j][0]not in diverse:
                    selected.append(j)
                    diverse.add(specs[j][0])
            first=set(selected)
            order=selected+[j for j in order if j not in first]
        start=evaluated
        witness=[]
        for j in order:
            if clock() or evaluated-start>=allowance:
                break
            name,indices=specs[j]
            ident=Term(name,tuple(frontier[h].t for h in indices)).identity
            if ident in considered:
                continue
            considered.add(ident)
            p=realize(frontier,specs[j],situation.target)
            evaluated+=1
            if p:
                p.route="composition"
                p.probability=float(model.p[j])
                p.latent=model.latent[j]
                retain(p)
            if len(witness)<3:
                witness.append(dict(operation=name,uses=[frontier[h].t.identity for h in indices],
                                    forecast=float(model.p[j]),matched=p.matches if p else None))
        trace.append(dict(step=step,mode="composition",offered=len(specs),used=evaluated-start,
                          distinct=len(points),matched=len(won),examples=witness))
        if evaluated==start:
            break
    if observations is not None:
        observations.extend((p.t,p.values)for p in points.values() if p.type==INT)
    chosen=order_matches(mind,situation,list(won.values()),source,method)[:max_matches]
    partial=sorted((p for p in points.values() if not p.matches),key=lambda p:(-p.goal[0],-p.goal[1],p.t.size,p.t.identity))
    reason="time" if clock() else "budget" if evaluated>=budget else "alternatives" if len(won)>=max_matches else "horizon"
    return Search(chosen,partial[:5],trace,evaluated,offered,reason,len(points))
