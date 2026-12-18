"""Pure operations on binary experiments. No adapters, knowledge of fields or grading data."""
from __future__ import annotations
from dataclasses import dataclass
from itertools import combinations
from functools import lru_cache

@dataclass(frozen=True)
class Local:
    args: tuple[int,...]
    truth: int
    def __call__(self,state):
        k=0
        for bit,a in enumerate(self.args):
            k |= (state >> a & 1)<<bit
        return (self.truth>>k)&1
    def constraints(self,value):
        if value not in (0,1):raise ValueError(value)
        for k in range(1<<len(self.args)):
            if (self.truth>>k)&1==value:continue
            yield tuple(2*a+(1-((k>>b)&1)) for b,a in enumerate(self.args))

@lru_cache(40)
def possible(n):
    if not 1<=n<=256:raise ValueError(n)
    pairs=[]
    for a,b in combinations(range(n),2):
        for t in range(2,16,2):
            # Remove maps invariant to either argument, and only those maps.
            if all(any(((t>>k)^(t>>(k^d)))&1 for k in range(4)) for d in (1,2)):
                pairs.append(Local((a,b),t))
    return (Local((),0),)+tuple(Local((a,),2) for a in range(n))+tuple(pairs)

def code(f,settings):
    return sum(int(f(x))<<i for i,x in enumerate(settings))

@lru_cache(32)
def codes(n,settings):
    if len(set(settings))!=len(settings) or any(x<1 or x>=1<<n for x in settings):
        raise ValueError('bad interventions')
    return tuple(code(f,settings) for f in possible(n))

def decode(n,settings,answers,seen=None,bad=0):
    keys=codes(n,tuple(settings))
    allseen=(1<<len(settings))-1
    if seen is None:seen=allseen
    if seen&~allseen or answers&~allseen or bad<0:raise ValueError('invalid calibration')
    return tuple(f for f,k in zip(possible(n),keys) if ((k^answers)&seen).bit_count()<=bad)

def fit(n,settings,observations,bad=0):
    """The learner gets only a matrix of binary replies. Missing is None."""
    if len(observations)!=len(settings) or not observations:raise ValueError('incomplete trial')
    accepted=[]
    for column in zip(*observations,strict=True):
        if not all(x in (0,1,None) for x in column):raise ValueError('bad bit')
        mask=sum((b is not None)<<i for i,b in enumerate(column))
        bits=sum((b==1)<<i for i,b in enumerate(column))
        hypotheses=decode(n,settings,bits,mask,bad)
        accepted.append(hypotheses[0] if len(hypotheses)==1 else None)
    return tuple(accepted)

def forward(model,x):
    return tuple(None if f is None else f(x) for f in model)

# Bit 2*a represents the negative literal. Bit 2*a+1 represents the positive.
def closure(n,clauses):
    g=[1<<i for i in range(2*n)]
    for clause in clauses:
        if not clause:return None
        a,b=clause[0],clause[-1]
        g[a^1]|=1<<b
        g[b^1]|=1<<a
    for i,neighbors in enumerate(g):
        if neighbors==(1<<i):continue
        incoming=1<<i
        for j,hops in enumerate(g):
            if hops&incoming:g[j]=hops|neighbors
    one=zero=0
    for k in range(n):
        if g[2*k]&(1<<(2*k+1)):one|=1<<k
        if g[2*k+1]&(1<<(2*k)):zero|=1<<k
    return None if one&zero else (one,zero)

def inverse(n,model,evidence,bad=0):
    """Return two masks of forced true and false inputs, or None for impossible readings."""
    if bad not in (0,1):raise ValueError('outside declared fault budget')
    pieces=[]
    for f,y in zip(model,evidence,strict=True):
        if f is None or y is None:continue
        if any(a<0 or a>=n for a in f.args):raise ValueError('outside control set')
        p=tuple(f.constraints(y))
        if p:pieces.append(p)
    trials=[-1]
    if bad:trials+=list(dict((p,i)for i,p in enumerate(pieces)).values())
    one=zero=(1<<n)-1
    consistent=False
    for omit in trials:
        forced=closure(n,(c for j,part in enumerate(pieces) if j!=omit for c in part))
        if forced is None:continue
        consistent=True
        one&=forced[0]
        zero&=forced[1]
        if not (one|zero):break
    return (one,zero) if consistent else None
