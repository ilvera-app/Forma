"""Infer a finite translation algebra directly from failed classifications.

A reusable reversible column commutes with the older columns. Its orbit returns to
the old subspace after d copies with some displacement b. Both d and b are unknown.
"""
from functools import lru_cache
from itertools import product
from .paths import require
from .latent_algebra import solve
from .growing_language import fit,canonical_machine


def reversible(table):
    return all(len(set(col))==len(table) for col in zip(*table))


def conflict_sets(evidence):
    # Cancel common continuations only for an invertible, commuting hypothesis.
    groups=[{} for _ in range(4)]
    for x,p in evidence.items():
        if p:continue
        for y,r in evidence.items():
            if not r:continue
            k=next(j for j in (3,2,1,0)if x[j]!=y[j])
            a,b=(x,y) if x[k]>y[k] else (y,x)
            groups[k].setdefault(a[k]-b[k],set()).add(tuple(a[i]-b[i] for i in range(k)))
    return groups


def reduce_word(word,basis):
    w=list(word)
    q=0
    for j in reversed(range(len(basis))):
        d,offset=basis[j]
        carry,r=divmod(w[j],d)
        q=q*d+r
        if carry:
            for i,v in enumerate(offset):w[i]+=v*carry
    return q


def digits(q,basis):
    w=[]
    for d,_ in basis:
        q,r=divmod(q,d)
        w.append(r)
    return tuple(w)


def compile_basis(basis,n):
    cols=[]
    for j in range(len(basis)):
        col=[]
        for q in range(n):
            w=list(digits(q,basis))
            w[j]+=1
            col.append(reduce_word(w,basis))
        cols.append(col)
    t,_=canonical_machine(cols)
    return t


def infer(evidence,cap=32,*,orders=None,allow_partial=False):
    conflicts=conflict_sets(evidence)
    best=None
    work=0
    bound=cap
    def visit(basis,n):
        nonlocal best,bound,work
        j=len(basis)
        if j==4:
            if orders is not None and n not in orders:return
            table=compile_basis(basis,n)
            output=fit(table,evidence)
            if output is None and allow_partial:
                from .growing_language import state
                values=[None]*n
                for x,y in evidence.items():
                    q=state(table,x)
                    require(values[q] in (None,y),"Invalid cancellation")
                    values[q]=y
                output=tuple(values)
            if output is not None:
                best=dict(code=dict(delta=table,output=output),basis=basis)
                bound=n-1
            return
        banned={}
        for count,offsets in conflicts[j].items():
            blocked=set()
            for word in offsets:
                blocked.add(reduce_word(word,basis))
                if len(blocked)==n:break
            banned[count]=blocked
        reps=[digits(q,basis) for q in range(n)]
        for d in range(1,bound//n+1):
            if d*n>bound:break
            if orders is not None and not any(m<=bound and m%(n*d)==0 for m in orders):continue
            checks=[(c//d,s)for c,s in banned.items() if c%d==0]
            if any(len(s)==n for _,s in checks):continue
            checks.sort(key=lambda t:-len(t[1]))
            for rep in reps:
                if d*n>bound:break
                work+=1
                if any(reduce_word(tuple(-c*v for v in rep),basis) in s for c,s in checks):continue
                visit(basis+((d,rep),),n*d)
    visit((),1)
    return dict(best or dict(code=None),tested=work)


def expand(bank,evidence,roots,mode="open"):
    # Extract the reversible structure from stored dynamics, without reading training labels.
    if mode=="scratch":return infer(evidence)
    saved=solve(bank,evidence)
    if saved["code"]:return dict(saved,route="reuse")
    orders={len(t) for t in roots if reversible(t)}
    if not orders:return dict(saved,route="unavailable")
    pred=infer(evidence,orders=orders if mode=="closed" else None)
    return dict(pred,route="expand")
