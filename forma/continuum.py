"""Persist the best partial computations even during periods with no complete program."""
import numpy as np
from . import carry,unified_search as u,unified_reflect as algebra,unified_rank as rank,concepts as c
from .paths import canonical,key,require,sha

def stamp():return key([carry.version(),sha(__file__)])

def advance(student,scope,rows,history=None,revision=None):
    revision=revision or stamp()
    carry.Situation(rows)
    require(2<=len(rows)<=128 and len(set(key(x)for x,y in rows))==len(rows),"Evidence")
    old,ledger,parts=carry.load_history(history,scope,rows,"build",revision)
    sample=sorted(rows,key=canonical)
    (memory,prio),freq=student.bank.consult(sample)
    s=u.Search(sample,carry.CAP)
    live=[];removed=[];loss=[]
    for t in old:
        failure=carry.counterexample(t,rows)
        s.cost+=1
        if failure is not None:
            ledger.append(failure);loss.append(failure);removed.append(t)
        else:
            live.append(t)
            s.solutions[t]=True
    for i,values in enumerate(zip(*s.inputs,strict=True)):s.admit(u.A(i),tuple(values))
    raw=list(s.pool)
    for constant in u.CONSTANTS:s.admit(constant,(constant.atom,)*s.n)
    anchor=list(s.pool)
    # A rejected function can still contain a useful partial result.
    inherited=list(dict.fromkeys(parts+carry.fragments(live+removed,[])))
    for t in inherited:s.run(t,"history")
    for t in memory:s.run(t,"archive")
    for op,parents in u.paths(anchor,0):
        if s.cost>=650:break
        s.extend(op,parents)
    for t in u.lift(raw,sample):
        if s.cost>=780:break
        s.run(t)
    edited=0
    for alt in carry.repairs(removed,s.d,old):
        if edited>=80:break
        s.run(alt,"revision");edited+=1
    visited=set(z.t for z in anchor)
    for bound in (2000,3330):
        nexts=u.beam([p for p in s.pool if p.t not in visited],18,prio)
        visited.update(p.t for p in nexts)
        proposals=[]
        for op,parents in u.paths(anchor+nexts,len(anchor)):
            weight=sum(p.t.size-.4*p.distance for p in parents)-1.4*prio.get(op,0.)
            proposals.append((weight,op,parents))
        for _,op,parents in sorted(proposals,key=lambda x:x[0]):
            if s.cost>=bound:break
            s.extend(op,parents)
    s.inverse()
    previous=len(s.solutions)
    algebra.integer_span(s)
    algebraic=len(s.solutions)-previous
    if not s.solutions:
        t=algebra.split_program(s)
        if t:s.run(t,"partition")
    s.branch()
    require(s.cost<=carry.CAP,"Limit")
    # Prefer different kinds of effect, keeping expressions rather than their old values.
    frontier=u.beam([p for p in s.pool if 3<=p.t.size<=12 and p.t.uses and
                   p.mask!=s.full and len(set(map(u.atom,p.col)))>1],32,prio)
    pieces=[p.t for p in frontier]
    ts=sorted(set(list(u.itertools.islice(u.valid_terms(s.solutions,s.d),48))+live),key=u.order)
    stats=dict(matches=len(s.solutions),effects=len(s.seen),partial=s.partial,guards=len(s.guards),
               reused=[j for j,t in enumerate(ts)if t in s.reused])
    if ts:
        x=rank.describe(sample,ts,stats,prio,freq)
        weights=student.model.predict_proba(x)[:,1]
        ts=[ts[j]for j in np.argsort(-weights,kind="stable")]
    best=ts[0]if ts else None
    saved=list(dict.fromkeys(ts[:1]+live+ts))[:carry.KEEP]
    state=dict(scope=scope,policy="build",observed=len(rows),evidence=key(rows),engine=revision,
               parent=key(history)if history else None,refuted=ledger,
               live=[v.code for v in saved],pieces=[p.code for p in pieces])
    return dict(state=state,proposal=u.print_program(best,s.d)if best else None,
           retained=best in live,attempts=s.cost,old=len(old),lost=len(loss),span=algebraic,
           partial=len(parts),made=bool(best and any(t in parts for t in best.parts())),
           after_hold=bool(history and not old and best),solutions=len(ts))
