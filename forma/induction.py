"""Discover a predictive state from experiments with an anonymous integer sequence interface."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as F
import itertools
import math
import random

from .concepts import Outside
from .motion import Machine,fit,Span,check,scalar,DEGREE,LIMIT,NODES,product,rowmul
from .paths import key


def probes(seed=4001):
    """No outcomes or prior solution identifiers are present in an experiment."""
    rng=random.Random(seed)
    stream=[(),*( (i,)for i in (0,1,-1,2,-2,3) )]
    stream.extend(itertools.product((0,1,-1),repeat=2))
    stream.extend((1,)*n for n in (3,4,6,9,12))
    stream.extend(tuple(rng.randint(-3,3)for _ in range(n))for n in (3,3,4,4,5,6,8,9,10,12))
    return list(dict.fromkeys(stream))


class Trial:
    def __init__(self,interface,budget=256,examples=()):
        check(1<=budget<=2048,"Invalid experiment budget")
        self.request=interface
        self.limit=budget
        self.known={}
        self.bills=[]
        self.charged=0
        self.steps=[]
        for word,value in examples:
            w=tuple(scalar(x)for x in word)
            check(len(w)<=512 and self.known.get(w,value)==value,"Conflicting observations")
            self.known[w]=scalar(value)
        self.initial=len(self.known)

    def collect(self,words):
        pending=list(dict.fromkeys(w for w in words if w not in self.known))
        if not pending:return
        check(len(pending)+self.charged<=self.limit,"Observation limit")
        for i in range(0,len(pending),48):
            batch=pending[i:i+48]
            self.charged+=len(batch)
            replies,origin=self.request(batch)
            self.bills.append(dict(count=len(batch),input=key(batch),response=key(replies),origin=origin))
            check(len(replies)==len(batch),"Insufficient response")
            for w,y in zip(batch,replies,strict=True):
                self.known[w]=scalar(y)

    def table(self,prefixes,tails):
        self.collect(p+s for p in prefixes for s in tails)
        return [[self.known[p+s]for s in tails]for p in prefixes]

    def conflict(self,m):
        for w in sorted(self.known,key=lambda x:(len(x),x)):
            try:
                if m is None:
                    if self.known[w]:return w
                elif self.known[w]!=m.solve(w):return w
            except Outside:return w
        return None

    def summary(self):
        return dict(charged=self.charged,budget=self.limit,given=self.initial,received=len(self.known),
              evidence=key(sorted(self.known.items())),observations=self.bills,experiments=self.steps)


def independent(mat):
    span=Span()
    return [j for j,v in enumerate(mat)if span.add(v)]


def infer(tests,prefixes,tails,degree=2):
    """Interpolate A for H(p) A(x) = H(p x), without reading implementation details."""
    n=len(prefixes)
    if n==0:
        yield Machine((0,),(((0,),),),1,(0,),1)
        return
    H=tests.table(prefixes,tails)
    f=tests.table(prefixes,[()])
    out=fit(H,f)
    start=tests.table([()],tails)[0]
    check(out is not None,"Dependent projection")
    transitions=[]
    interpolation=[]
    for event in NODES[:degree+1]:
        now=tests.table([p+(event,)for p in prefixes],tails)
        m=fit(H,now)
        check(m is not None,"Ambiguous update")
        transitions.append(tuple(x for row in m for x in row))
        interpolation.append(event)
        powers=[[a**j for j in range(len(transitions))]for a in interpolation]
        coeff=fit(powers,transitions)
        check(coeff is not None,"Inconsistent event paths")
        result=[tuple(tuple(row[i:i+n])for i in range(0,len(row),n))for row in coeff]
        yield Machine.from_rational(start,result,[v for v, in out])

def explore(tests,*,limit=6,degree=2,seed=4001):
    """Refine the basis using only observed contradictions. No equivalence oracle."""
    check(1<=limit<=LIMIT and 0<=degree<=DEGREE,"Unbounded state request")
    tests.collect(probes(seed))
    P={(),(0,),(1,)}
    S={(),(0,),(1,)}
    order=lambda w:(len(w),sum(abs(x)for x in w),tuple(-x for x in w))
    for _ in range(2*limit+2):
        ps=sorted(P,key=order)
        ts=sorted(S,key=order)
        raw=tests.table(ps,ts)
        rows=independent(raw)
        width=len(rows)
        check(width<=limit,"Need more dimensions")
        cols=independent(zip(*(raw[i]for i in rows)))if rows else []
        check(len(cols)==width,"Inconsistent span")
        p0=[ps[i]for i in rows]
        tails=[ts[i]for i in cols]
        for m in infer(tests,p0,tails,degree):
            failed=tests.conflict(m)
            tests.steps.append(dict(proposal=key(m.tag),width=width,degree=m.degree,
                                    observations=len(tests.known),failure=failed,
                                    coordinates=tails,examples=p0))
            if failed is None:
                # The zero machine has a zero-dimensional observable subspace.
                return m
        before=len(P)+len(S)
        P.update(failed[:i]for i in range(len(failed)+1))
        S.update(failed[i:]for i in range(len(failed)+1))
        if len(P)+len(S)==before and tails:
            # A scalar prefix can agree while one of its continuation
            # coordinates disagrees. Find the first transition responsible
            # and extend the separating experiment by that event.
            actual=tests.table([failed[:j]for j in range(len(failed)+1)],tails)
            for j,event in enumerate(failed):
                ideal=rowmul(actual[j],m.ideal(event))
                if ideal==tuple(actual[j+1]):continue
                for pos,(pred,y)in enumerate(zip(ideal,actual[j+1],strict=True)):
                    if pred!=y:S.add((event,)+tails[pos])
                break
        check(len(P)+len(S)>before,"Unsupported event law")
    raise Outside("Reconsideration limit")


def acquire(interface,*,examples=(),budget=256,limit=6,degree=2,seed=4001):
    t=Trial(interface,budget,examples)
    try:
        m=explore(t,limit=limit,degree=degree,seed=seed)
        from .motion import compact,complexity
        new=compact(m)
        check(t.conflict(new)is None,"Compressed proposal violated measurements")
        return new,dict(**t.summary(),outcome="candidate",reason=None,dimension=new.width,
                before=complexity(m),after=complexity(new),changed_axes=new.tag!=m.tag),t
    except Outside as e:
        return None,dict(**t.summary(),outcome="hold",reason=str(e)),t


def project(m,examples,*,reserve=1):
    """Make a second prediction by changing only the readout of an older experience.

    Examples must overdetermine the solution. Reject duplicate evidence, hard
    contradictions, or an exact interpolant with insufficient support.
    """
    distinct={}
    for word,y in examples:
        w=tuple(scalar(x)for x in word)
        check(len(w)<=512 and distinct.get(w,y)==y,"Inconsistent new observation")
        distinct[w]=scalar(y)
    if len(distinct)<m.width+max(1,reserve):return None
    h=[m.coordinates(w)for w in distinct]
    target=[(v,)for v in distinct.values()]
    cols=independent(zip(*h))
    if not cols:return None
    # All of the old observable coordinates must be identifiable on the new observations.
    if len(cols)!=m.width:return None
    solution=fit(h,target)
    if solution is None:return None
    candidate=m.project([v for v, in solution])
    if not all(candidate.solve(a)==b for a,b in distinct.items()):return None
    return candidate
