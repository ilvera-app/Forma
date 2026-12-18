"""Induce exact sparse affine relations and short decision programs over a shared observation graph."""
from fractions import Fraction
from functools import lru_cache
import itertools,math
from . import unified_search as u,concepts as c
from .paths import key,canonical
from .unified_inquiry import derive
from .unified_memory import describe

T=u.T;L=u.L
def integer_span(state):
    # Find scalar changes of coordinates from two distinct effects, verify every remaining equation.
    if not all(type(y)is int for y in state.goal):return
    y=state.goal
    for p in list(state.pool):
        if p.kind!=c.INT or not p.t.uses or p.t.size>8:continue
        x=p.col
        j=next((k for k,v in enumerate(x)if v!=x[0]),None)
        if j is None:continue
        a=Fraction(y[j]-y[0],x[j]-x[0]);b=y[0]-x[0]*a
        if not a or max(abs(a.numerator),a.denominator,abs(b.numerator),b.denominator)>256:continue
        if not all(a*i+b==o for i,o in zip(x,y)):continue
        t=p.t
        if a.numerator!=1:t=T("product",(t,L(a.numerator)))
        shift=b*a.denominator
        if shift:t=T("combine",(t,L(int(shift))))
        if a.denominator!=1:t=T("quotient",(t,L(a.denominator)))
        state.run(t,"affine")

def split_program(state):
    # Minimize description length over complementary subsets, keeping counterexamples local.
    n=state.n
    predicates=sorted(((m,min(ts,key=u.order))for m,ts in state.guards.items()),key=lambda z:u.order(z[1]))
    leaves=sorted(((m,min(ts,key=u.order))for m,ts in state.branches.items()),key=lambda z:u.order(z[1]))
    @lru_cache(maxsize=2048)
    def fit(mask,depth):
        for m,t in leaves:
            if m&mask==mask:return t
        if depth==0 or mask.bit_count()<4:return None
        candidates={}
        for m,condition in predicates[:110]:
            left=mask&m;right=mask^left
            if min(left.bit_count(),right.bit_count())<2:continue
            k=min(left,right)
            if k in candidates:continue
            strength=sum(max(((w&v).bit_count()for w,t in leaves[:100]),default=0)for v in (left,right))
            candidates[k]=(condition.size-.85*strength,left,right,condition)
        best=None
        for _,left,right,g in sorted(candidates.values(),key=lambda z:z[0])[:6]:
            a=fit(left,depth-1)
            if a is None:continue
            b=fit(right,depth-1)
            if b is None:continue
            proposal=T("choose",(g,a,b))
            if proposal.size<=35 and (best is None or u.order(proposal)<u.order(best)):best=proposal
        return best
    return fit(state.full,3)

def reflect(agent,observations,seeds=()):
    rows=sorted(observations,key=canonical)
    state=u.Search(rows,4000)
    knowledge,freq=agent.bank.consult(rows)
    memory,prior=knowledge
    # Keep contradictory calls as obligations. Every candidate faces the same rows.
    for i,values in enumerate(zip(*state.inputs,strict=True)):state.admit(u.A(i),tuple(values))
    inputs=list(state.pool)
    for constant in u.CONSTANTS:state.admit(constant,(constant.atom,)*state.n)
    anchor=list(state.pool)
    for seed in seeds:
        state.run(seed,"seed")
        for t in seed.parts():
            if t.args and t.uses and t.uses<=set(range(state.d)):state.run(t,"component")
    for t in memory:state.run(t,"experience")
    for op,parents in u.paths(anchor,0):
        if state.cost>=600:break
        state.extend(op,parents)
    for t in u.lift(inputs,rows):
        if state.cost>=780:break
        state.run(t)
    old=len(anchor);visited={p.t for p in anchor}
    for cutoff in (2100,3420):
        links=u.beam([p for p in state.pool[old:]if p.t not in visited],18,prior)
        visited.update(p.t for p in links)
        proposals=[]
        for op,parents in u.paths(anchor+links,len(anchor)):
            score=sum(p.t.size-.4*p.distance for p in parents)-1.4*prior.get(op,0.)
            proposals.append((score,op,parents))
        for _,op,parents in sorted(proposals,key=lambda q:q[0]):
            if state.cost>=cutoff:break
            state.extend(op,parents)
    state.inverse()
    previous=len(state.solutions)
    integer_span(state)
    algebra=len(state.solutions)-previous
    if not state.solutions:
        t=split_program(state)
        if t:state.run(t,"partition")
    partition=len(state.solutions)>previous+algebra
    if not state.solutions:
        atoms=[u.A(i)for i in range(state.d)]+list(u.CONSTANTS)
        for t in seeds:
            if any(w.name in u.BINDS for w in t.parts()):continue
            for alt in c.local_changes(t,atoms):
                if state.cost>=4000:break
                if alt.uses:state.run(alt,"local")
    candidates=list(itertools.islice(u.valid_terms(state.solutions,state.d),48))
    candidates=[t for t in candidates if all(c.same(u.eval_term(t,x),y)for x,y in rows)]
    chosen=next(iter(candidates),None)
    result=agent.describe(chosen,state.d,chosen in state.reused)if chosen else None
    return dict(answer=result,cost=state.cost,guards=len(state.guards),affine=algebra,
                partition=partition,possible=len(candidates),initial=previous)
