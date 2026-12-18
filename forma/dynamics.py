"""Learn effects from observable histories. The learner has no access to the target state.

A dimension is a continuation which can distinguish two pasts. A model is an
executable compression of the experiments made so far. Admission of a model
for a local preview does not certify unseen behavior. See studies/CONSEQUENCES.md.
"""
from __future__ import annotations

from collections import Counter,deque
from dataclasses import dataclass
from functools import cached_property
from itertools import product
import math
import random

from .paths import canonical,digest,key,require


class Exhausted(ValueError):
    """Stop acquiring. The remaining hypothesis is unverified."""


def word(seq,n):
    t=tuple(seq)
    require(len(t)<=4096 and all(type(a)is int and 0<=a<n for a in t),"Invalid action history")
    return t


def effect(x):
    require(type(x)is int and 0<=x<2**31,"Need an observed discrete effect")
    return x


@dataclass(frozen=True)
class Dynamics:
    output:tuple
    transitions:tuple

    def __post_init__(self):
        n=len(self.output)
        require(n==len(self.transitions)and 0<n<=512,"Invalid state dimension")
        require(0<self.width<=256,"Invalid action dimension")
        for y,edges in zip(self.output,self.transitions,strict=True):
            effect(y)
            require(len(edges)==self.width and all(type(q)is int and 0<=q<n for q in edges),
                    "Missing successor")

    def __len__(self):return len(self.output)

    @property
    def width(self):return len(self.transitions[0])

    @cached_property
    def identity(self):return key(self.pack())

    def pack(self):
        return dict(outputs=list(self.output),successors=list(map(list,self.transitions)))

    @classmethod
    def restore(cls,data):
        return cls(tuple(data["outputs"]),tuple(map(tuple,data["successors"])))

    def advance(self,history,q=0):
        for a in history:
            q=self.transitions[q][a]
        return q

    def forecast(self,history,q=0):
        return self.output[self.advance(history,q)]

    @cached_property
    def access(self):
        """One shortest observed-language path to each learned state."""
        reached={0:()}
        todo=deque([0])
        while todo:
            q=todo.popleft()
            for a,j in enumerate(self.transitions[q]):
                if j not in reached:
                    reached[j]=reached[q]+(a,)
                    todo.append(j)
        return reached

    def difference(self,other,q=0,r=0,actions=None):
        """Shortest separating future, or no difference for these two finite models."""
        require(self.width==other.width,"Different event spaces")
        allowed=tuple(range(self.width))if actions is None else word(actions,self.width)
        start=(q,r)
        todo=deque([start])
        seen={start:None}
        while todo:
            pair=todo.popleft()
            i,j=pair
            if self.output[i]!=other.output[j]:
                trace=[]
                while seen[pair]is not None:
                    pair,k=seen[pair]
                    trace.append(k)
                return tuple(reversed(trace))
            for a in allowed:
                p=(self.transitions[i][a],other.transitions[j][a])
                if p not in seen:
                    seen[p]=(pair,a)
                    todo.append(p)
        return None

    def collapsed(self):
        """Removal control. Keep only the most common effect after each visible response."""
        public=list(dict.fromkeys(self.output))
        lookup={v:j for j,v in enumerate(public)}
        after=[[Counter()for _ in range(self.width)]for v in public]
        for x,edges in zip(self.output,self.transitions,strict=True):
            for a,q in enumerate(edges):
                after[lookup[x]][a][lookup[self.output[q]]]+=1
        return Dynamics(tuple(public),tuple(tuple(c.most_common(1)[0][0]for c in t)for t in after))


class Instrument:
    """One resettable, versioned source of responses. Only visible outcomes are public."""
    def __init__(self,width,observe,identity,budget):
        require(type(width)is int and 1<=width<=256 and identity and callable(observe)
                and type(budget)is int and 0<budget<=2_000_000,"Invalid observation budget")
        self.width=width
        self.__observe=observe
        self.identity=identity
        self.budget=budget
        self.responses={}
        self.events=0
        self.retested=0
        self.conflict=None

    def __call__(self,seq,*,again=False):
        seq=word(seq,self.width)
        require(not self.conflict,"Opposing observations")
        if seq in self.responses and not again:
            return self.responses[seq]
        if self.cost>=self.budget:
            raise Exhausted("Observation budget")
        value=effect(self.__observe(seq))
        self.events+=len(seq)
        if seq in self.responses:
            self.retested+=1
            if self.responses[seq]!=value:
                self.conflict=dict(history=seq,first=self.responses[seq],second=value,source=self.identity)
                raise ValueError("Non-deterministic observation")
        self.responses[seq]=value
        return value

    @property
    def cost(self):
        return len(self.responses)+self.retested

    def transcript(self):
        return dict(source=self.identity,width=self.width,events=self.events,checks=self.retested,
                    observations=[[list(k),v]for k,v in self.responses.items()],conflict=self.conflict)


class Student:
    def __init__(self,reader,*,dimensions=(),limit=128):
        self.reader=reader
        self.alphabet=range(reader.width)
        self.dimensions=list(dict.fromkeys([(),*[word(t,reader.width)for t in dimensions]]))
        require(len(self.dimensions)<=512 and 1<=limit<=512,"State or coordinate limit")
        self.limit=limit
        self.access=[()]
        self.features={}
        self.changed=[]
        self.refuted=[]
        self.model=None
        self.initial=None
        self.stop=None

    def row(self,t):
        """Preserve old coordinates and compute just the newly demanded dimensions."""
        v=self.features.get(t,())
        if len(v)<len(self.dimensions):
            v=(*v,*(self.reader(t+suffix)for suffix in self.dimensions[len(v):]))
            self.features[t]=v
        return v

    def close(self):
        """Every predicted single-event successor must have an addressable representative."""
        known={self.row(s):j for j,s in enumerate(self.access)}
        require(len(known)==len(self.access),"A previous distinction was lost")
        outputs=[]
        edges=[]
        # Iterate a growing queue, including each state just discovered.
        for s in self.access:
            outputs.append(self.reader(s))
            row=[]
            for a in self.alphabet:
                child=s+(a,)
                x=self.row(child)
                if x not in known:
                    if len(self.access)>=self.limit:
                        raise Exhausted("State budget")
                    known[x]=len(self.access)
                    self.access.append(child)
                row.append(known[x])
            edges.append(tuple(row))
        model=Dynamics(tuple(outputs),tuple(edges))
        require(all(model.advance(s)==i for i,s in enumerate(self.access)),"Lost state witness")
        self.model=model
        if self.initial is None:
            self.initial=model
        self.changed.append(dict(states=len(model),dimensions=len(self.dimensions),model=model.identity,
                                 cost=self.reader.cost,events=self.reader.events))
        return model

    def split(self,seq,source):
        model=self.model
        require(model is not None,"No initial forecast")
        expected=model.forecast(seq)
        actual=self.reader(seq)
        require(expected!=actual,"A teaching event needs a refutation")
        states=[0]
        for a in seq:states.append(model.transitions[states[-1]][a])
        def result(i):
            return self.reader(self.access[states[i]]+seq[i:])
        lo,hi=0,len(seq)
        # Compare actual and compressed pasts with the same future appended.
        while hi-lo>1:
            mid=(lo+hi)//2
            if result(mid)==actual:lo=mid
            else:hi=mid
        suffix=seq[hi:]
        left=self.access[states[lo]]+(seq[lo],)
        right=self.access[states[hi]]
        require(suffix not in self.dimensions and result(lo)!=result(hi)and
                model.advance(left)==model.advance(right),"No new future distinction")
        self.refuted.append(dict(trace=seq,source=source,previous=model.identity,expected=expected,
                observed=actual,left=left,right=right,distinction=suffix,
                left_observed=result(lo),right_observed=result(hi)))
        self.dimensions.append(suffix)
        require(len(self.close())>len(model),"Failed to separate the two histories")

    def reconcile(self):
        while True:
            bad=next((x for x,y in self.reader.responses.items()if self.model.forecast(x)!=y),None)
            if bad is None:
                return
            self.split(bad,"remembered observation")

    def challenges(self,depth=2):
        """Test existing aliases with previously unasked short continuations."""
        for n in range(1,depth+1):
            for future in product(self.alphabet,repeat=n):
                for past in self.access:
                    for move in self.alphabet:
                        x=past+(move,)+future
                        if x not in self.reader.responses:
                            yield x

    def learn(self,method="adaptive",seed=317,depth=2,examples=(),exploration=.5):
        require(method in ("adaptive","uniform","first","stream"),"Invalid practice policy")
        require(0<=depth<=4 and 0<=exploration<=1,"Practice limits")
        rng=random.Random(seed)
        def spontaneous():
            length=rng.randint(1,6)
            return tuple(rng.choices(self.alphabet,k=length))
        try:
            self.close()
            if method=="first":
                self.stop="initial model"
                return self.model
            self.reconcile()
            for seq in examples:
                before=self.model.forecast(seq)
                if self.reader(seq)!=before:
                    self.split(seq,"experienced trajectory")
                    self.reconcile()
            stream=self.challenges(depth)if method=="adaptive"else iter(())
            repeated=0
            while method!="stream"and self.reader.cost<self.reader.budget:
                if method=="adaptive"and rng.random()>.20*exploration:
                    seq=next(stream,None)
                    if seq is None:
                        seq=spontaneous()
                else:
                    seq=spontaneous()
                if seq in self.reader.responses:
                    repeated+=1
                    if repeated>=200:
                        break
                    continue
                repeated=0
                expected=self.model.forecast(seq)
                if self.reader(seq)!=expected:
                    self.split(seq,method)
                    self.reconcile()
                    if method=="adaptive":
                        stream=self.challenges(depth)
            self.stop="completed observations"
        except Exhausted as e:
            self.stop=str(e)
        return self.model

    def summary(self):
        inconsistent=sum(self.model is None or self.model.forecast(x)!=y for x,y in self.reader.responses.items())
        return dict(queries=self.reader.cost,events=self.reader.events,models=self.changed,counterexamples=self.refuted,
                    dimensions=self.dimensions,remaining_conflicts=inconsistent,stop=self.stop,
                    revision=self.reader.identity,model=self.model.identity if self.model else None)


def judge_paths(width,total,*,excluded,seed=82239,shortest=9,longest=24):
    """Reserve distinct longer trajectories after fixing the student. Never return their effects to it."""
    require(1<=total<=65536 and 1<=shortest<=longest<=256,"Invalid judge budget")
    seen=set(excluded)
    sample=random.Random(seed)
    result=[]
    for _ in range(total*100):
        x=tuple(sample.choices(range(width),k=sample.randint(shortest,longest)))
        if x not in seen:
            result.append(x)
            seen.add(x)
            if len(result)==total:return result
    raise Exhausted("Too few distinct judge paths")


@dataclass(frozen=True)
class Need:
    """A signed constraint on the observable consequence of a future test."""
    name:str
    test:tuple
    values:tuple
    desired:bool=True

    def __post_init__(self):
        require(bool(self.name and self.values)and type(self.desired)is bool,"Unbound requirement")
        for y in self.values:effect(y)

    def test_on(self,model,state):
        return (model.forecast(self.test,state)in self.values)==self.desired

    def report(self):
        return dict(property=self.name,test=self.test,values=self.values,required=self.desired)


def policy(model,starts,requirements,allowed,*,throughout=(),limit=5,max_work=12000):
    """Shortest worst-case contingent plan. Branch on visible effects only, never on a hidden state."""
    allowed=tuple(dict.fromkeys(word(allowed,model.width)))
    require(requirements and starts and 0<=limit<=16 and 0<max_work<=100000,"Planning budget")
    for item in [*requirements,*throughout]:word(item.test,model.width)
    states=tuple(sorted(set(model.advance(word(x,model.width))for x in starts)))
    require(len({model.output[q]for q in states})==1,"Initial visible states must agree")
    visits=0
    cache={}
    def all_met(terms,qs):
        return all(d.test_on(model,q)for d in terms for q in qs)
    def search(qs,depth):
        nonlocal visits
        k=(qs,depth)
        if k in cache:
            return cache[k]
        visits+=1
        if visits>max_work:
            raise Exhausted("Plan search budget")
        best=None
        if all_met(throughout,qs):
            if all_met(requirements,qs):
                best=dict(stop=True,cost=0)
            elif depth:
                choices=[]
                for a in allowed:
                    groups={}
                    for q in qs:
                        r=model.transitions[q][a]
                        groups.setdefault(model.output[r],set()).add(r)
                    if len(groups)==1 and next(iter(groups.values()))==set(qs):
                        continue
                    branches={}
                    for y,subset in sorted(groups.items()):
                        answer=search(tuple(sorted(subset)),depth-1)
                        if answer is None:break
                        branches[str(y)]=answer
                    if len(branches)==len(groups):
                        cost=1+max(v["cost"]for v in branches.values())
                        choices.append(dict(stop=False,action=a,after=branches,cost=cost))
                if choices:
                    best=min(choices,key=lambda p:(p["cost"],len(canonical(p)),allowed.index(p["action"])))
        cache[k]=best
        return best
    decision=None
    stop=None
    try:
        for depth in range(limit+1):
            decision=search(states,depth)
            if decision:break
    except Exhausted as ex:
        stop=str(ex)
    return dict(plan=decision,visited=visits,scope=dict(allowed=allowed,maximum_steps=limit,model=model.identity,
                requirements=[v.report()for v in requirements],invariants=[v.report()for v in throughout]),
                states=states,unresolved=None if decision else stop or "No robust plan found within budget",
                principal="all listed possible histories",permission=None)


def enact(observe,start,proposal,requirements,throughout=()):
    """Test a fixed policy in a fresh source. Each replay starts from zero."""
    seq=tuple(start)
    steps=[]
    def measure(needs):
        findings=[]
        for c in needs:
            response=effect(observe(seq+c.test))
            findings.append(dict(condition=c.name,actual=response,met=(response in c.values)==c.desired))
        return findings
    def record(action=None):
        data=measure(throughout)
        reply=effect(observe(seq))
        steps.append(dict(action=action,response=reply,conditions=data))
        return reply,all(c["met"]for c in data)
    plan=proposal.get("plan")
    _,safe=record()
    error=None
    while safe and plan and not plan["stop"]:
        a=plan["action"]
        require(a in proposal["scope"]["allowed"]and len(steps)<=proposal["scope"]["maximum_steps"],
                "Unapproved or excessive plan")
        seq+=(a,)
        y,safe=record(a)
        plan=plan["after"].get(str(y))
        if not plan:
            error="Unpredicted response"
    results=measure(requirements)
    return dict(start=start,finish=seq,steps=steps,goals=results,
                passed=bool(safe and plan and plan["stop"]and all(v["met"]for v in results)),
                issue=error or (None if safe else "Invariant contradicted"))


def evaluate(model,records):
    """Keep actual outcomes, costs and the first falsifying input recoverable."""
    require(records,"Missing measurements")
    n=0
    witness=None
    for t,y in records:
        x=model.forecast(t)
        if x==y:n+=1
        elif witness is None:
            witness=dict(inputs=t,expected=y,observed=x)
    return dict(matches=n,tested=len(records),mistakes=len(records)-n,example=witness,source=key(records))
