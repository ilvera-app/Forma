"""Exact recurrent relations inferred from experiments, with no executable source payload.

A state is a vector of responses to independent continuations of a history.
A next event acts by a matrix polynomial. The stored form has only small signed
integers, atom and dimension limits. Composition cannot use a later answer to
supply an earlier one.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as F
from functools import cached_property,lru_cache
import itertools
import json
import math

from .concepts import Outside
from .paths import canonical,require,key

LIMIT=8
DEGREE=3
NODES=(0,1,-1,2)
TAG="linear-history.1"


def check(ok,why):
    if not ok:raise Outside(why)


def scalar(n,bits=128):
    check(type(n)is int and n.bit_length()<=bits,"Integer outside prediction budget")
    return n


def guard(v):
    if isinstance(v,F):
        scalar(v.numerator,1600)
        scalar(v.denominator,1600)
    else:scalar(v,1600)
    return v


def rowmul(x,table):
    check(len(x)==len(table),"Different transition width")
    return tuple(sum(a*b for a,b in zip(x,col,strict=True)if a and b)for col in zip(*table,strict=True))


def product(m,n):
    return tuple(rowmul(row,n)for row in m)


def fit(a,b):
    """Solve A X = B. Return unknown on non-uniqueness or contradiction."""
    check(bool(a)and len(a)==len(b)and bool(b[0])and bool(a[0]),"Empty experiment")
    n,k=len(a[0]),len(b[0])
    rows=[]
    for r,t in zip(a,b,strict=True):
        check(len(r)==n and len(t)==k,"Unshaped experiment")
        rows.append([F(v)for v in (*r,*t)])
    for i in range(n):
        pos=next((j for j in range(i,len(rows))if rows[j][i]),None)
        if pos is None:return None
        rows[i],rows[pos]=rows[pos],rows[i]
        pivot=rows[i][i]
        rows[i]=[guard(v/pivot)for v in rows[i]]
        for j,r in enumerate(rows):
            if i==j or not r[i]:continue
            fact=r[i]
            rows[j]=[guard(v-fact*w)for v,w in zip(r,rows[i],strict=True)]
    if any(any(r[n:])for r in rows[n:]):return None
    return tuple(tuple(r[n:])for r in rows[:n])


class Span:
    def __init__(self):
        self.basis={}

    def add(self,v):
        x=[F(a)for a in v]
        for j in sorted(self.basis):
            if not x[j]:continue
            a=x[j]
            x=[guard(z-a*w)for z,w in zip(x,self.basis[j],strict=True)]
        pos=next((i for i,t in enumerate(x) if t),None)
        if pos is None:return False
        self.basis[pos]=tuple(guard(t/x[pos])for t in x)
        return True

    def __len__(self):return len(self.basis)


def fixed(row):
    d=math.lcm(*(F(x).denominator for x in row))
    scalar(d,72)
    return tuple(scalar(int(F(x)*d),96)for x in row),d


def entries(raw,n):
    check(isinstance(raw,(tuple,list))and len(raw)==n,"Changed number of components")
    return tuple(scalar(x,96)for x in raw)


@dataclass(frozen=True)
class Machine:
    first:tuple
    coefficients:tuple
    divisor:int
    readout:tuple
    scale:int

    @cached_property
    def width(self):return len(self.first)

    @cached_property
    def degree(self):return len(self.coefficients)-1

    def __post_init__(self):
        check(1<=self.width<=LIMIT and 0<=self.degree<=DEGREE,"Unrepresentable transition")
        check(0<scalar(self.divisor,72)and 0<scalar(self.scale,72),"Invalid output scale")
        entries(self.first,self.width)
        entries(self.readout,self.width)
        for mat in self.coefficients:
            check(len(mat)==self.width,"Non-square transition")
            for r in mat:entries(r,self.width)

    @cached_property
    def size(self):
        return 2+sum(int(x!=0)for r in self.coefficients for t in r for x in t)+sum(
                    int(v!=0) for v in (*self.first,*self.readout))

    @cached_property
    def tag(self):
        return canonical([TAG,self.first,self.coefficients,self.divisor,self.readout,self.scale]).decode()

    @classmethod
    def from_rational(cls,start,tables,end):
        k=len(start)
        x,div=fixed([q for t in tables for r in t for q in r])
        current=iter(x)
        polynomials=tuple(tuple(tuple(next(current)for _ in range(k))for _ in range(k))for _ in tables)
        output,s=fixed(end)
        return cls(tuple(start),polynomials,div,output,s)

    @classmethod
    def load(cls,code):
        check(type(code)is str and len(code)<16384,"Large transition")
        try:entry=json.loads(code)
        except (ValueError,TypeError,RecursionError):raise Outside("Missing transition")from None
        check(type(entry)is list and len(entry)==6 and entry[0]==TAG,"Unknown transition")
        _,start,c,div,out,d=entry
        check(type(start)is list and type(c)is list and 1<=len(c)<=DEGREE+1 and 1<=len(start)<=LIMIT,
              "Malformed dimensions")
        n=len(start)
        check(all(type(t)is list and len(t)==n for t in c),"Malformed matrix")
        result=cls(entries(start,n),tuple(tuple(entries(b,n)for b in t)for t in c),div,entries(out,n),d)
        check(result.tag==code,"Ambiguous motion encoding")
        return result

    @cached_property
    def sparse(self):
        return tuple(tuple((i,k,m[i][j]) for k,m in enumerate(self.coefficients)
                            for i in range(self.width)if m[i][j])for j in range(self.width))

    def advance(self,state,x):
        scalar(x)
        mult=(1,x,x*x,x*x*x)
        result=[]
        for terms in self.sparse:
            z=sum(state[i]*mult[k]*a for i,k,a in terms)
            q,r=divmod(z,self.divisor)
            check(not r,"Transition predicts an unobserved fraction")
            result.append(scalar(q,512))
        return tuple(result)

    def coordinates(self,word):
        check(type(word)in (list,tuple)and len(word)<=512,"Finite event sequence required")
        s=self.first
        for x in word:s=self.advance(s,x)
        return s

    def value(self,s):
        q,r=divmod(sum(a*b for a,b in zip(s,self.readout,strict=True)),self.scale)
        check(not r,"Observation predicted a fractional quantity")
        return scalar(q)

    def solve(self,word):return self.value(self.coordinates(word))

    def project(self,v):
        out,scale=fixed(v)
        return Machine(self.first,self.coefficients,self.divisor,out,scale)

    def as_term(self,source):
        from .concepts import Term
        return Term("history",(source,),self.tag)

    def ideal(self,x):
        n=self.width
        return tuple(tuple(F(sum(m[i][j]*x**k for k,m in enumerate(self.coefficients)),self.divisor)
                     for j in range(n))for i in range(n))


@lru_cache(maxsize=256)
def unpack(tag):
    return Machine.load(tag)


def compare(left,right):
    """Proof over all finite words of integers in the ideal rational model.

    At degree d, d+1 distinct samples span every polynomial transition.
    Every reachable row belongs to the closed subspace built here. If the
    difference of the two readouts vanishes on that space it vanishes on
    every history. A failed check returns an actual sequence of events.
    """
    axes=NODES[:max(left.degree,right.degree)+1]
    direct=[(a,left.ideal(a),right.ideal(a))for a in axes]
    pending=[((),left.first,right.first)]
    known=Span()
    def observation(m,u):
        return sum(F(v*w,m.scale)for v,w in zip(u,m.readout,strict=True))
    for word,l,r in pending:
        if not known.add((*l,*r)):continue
        one,two=observation(left,l),observation(right,r)
        if one!=two:
            return dict(equivalent=False,word=list(word),values=[str(one),str(two)],rank=len(known))
        for a,b,c in direct:
            pending.append((word+(a,),rowmul(l,b),rowmul(r,c)))
    return dict(equivalent=True,rank=len(known),samples=len(axes),
                scope="rational state dynamics for every finite integer sequence, before resource bounds")


def differential(m):
    """Build new observables as differences of predictions about future events.

    Differences are integral on integral histories. Every candidate coordinate
    is generated by word extension and subtraction. There is no per-problem
    assignment of a semantic role to any of these dimensions.
    """
    n=m.width
    eye=tuple(tuple(F(int(i==j))for j in range(n))for i in range(n))
    if not any(m.readout):return m
    def minus(a,b):
        return tuple(tuple(x-y for x,y in zip(r,s,strict=True))for r,s in zip(a,b,strict=True))
    def right(a,v):
        return tuple(sum(x*y for x,y in zip(r,v,strict=True))for r in a)
    pending=[tuple(F(x,m.scale)for x in m.readout)]
    levels=[m.ideal(i)for i in range(m.degree+1)]
    ops=[minus(levels[0],eye)]
    while len(levels)>1:
        levels=[minus(a,b)for a,b in zip(levels[1:],levels[:-1],strict=True)]
        ops.append(levels[0])
    cols=[]
    basis=Span()
    for v in pending:
        if not basis.add(v):continue
        cols.append(v)
        if len(cols)==n:break
        pending.extend(right(a,v)for a in ops)
    if len(cols)!=n:return m
    # If old predictive state is z, its new coordinates are z T. Solve
    # T B = A T for the new update B rather than rounding an inverse.
    T=tuple(zip(*cols,strict=True))
    first=rowmul(m.first,T)
    if any(v.denominator!=1 for v in first):return m
    matrices=[]
    for a in m.coefficients:
        product_=product(a,T)
        changed=fit(T,[tuple(v/m.divisor for v in r)for r in product_])
        check(changed is not None,"Dependent differential coordinates")
        matrices.append(changed)
    new=Machine.from_rational([int(v)for v in first],matrices,[1]+[0]*(n-1))
    check(compare(m,new)["equivalent"],"Basis change altered behavior")
    return new


def complexity(m):
    # A preference for short updates. Deciding equality always uses exact algebra.
    return (m.divisor.bit_length()+m.scale.bit_length(),
          sum(abs(v).bit_length()for r in m.coefficients for row in r for v in row)+
          sum(abs(t).bit_length()for t in (*m.first,*m.readout)))


def compact(m):
    try:
        candidate=differential(m)
        if complexity(candidate)<=complexity(m):return candidate
    except Outside:
        pass
    return m
