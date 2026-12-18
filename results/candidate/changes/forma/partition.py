"""Build a behavior from complementary partial matches and an inferred distinction.

Rows where both branches work impose no constraint on the predicate. Every
accepted expression, including a combined one, is executed on all the rows.
"""
from __future__ import annotations

from types import SimpleNamespace
import itertools
import math
import time
import numpy as np

from .concepts import BOOL,INT,REAL,TEXT,ITEMS,OPS,Term,arg,literal,same,simplify
from .imagine import Point,Situation,Search,ATOMS,moves,realize
from .paths import key,require


def mask(values):
    return sum(int(bool(x))<<i for i,x in enumerate(values))


def infer(sit,brain,*,budget=1280,learned=True,deadline=None,solutions=6):
    require(1<=budget<=4096 and 1<=solutions<=48,"Invalid split-search budget")
    start=time.monotonic()
    stop=lambda:deadline is not None and time.monotonic()>deadline
    full=(1<<len(sit.rows))-1
    kinds={sit.output_kind,*(type_name(p)for p in sit.columns)}
    constants=[literal(k) for k in ATOMS if type_name([k])in kinds]
    leaves=[arg(i)for i in range(sit.input_n)]+constants
    available=[]
    represented={}
    hypotheses={}
    claims={}
    comparisons={}
    joins={}
    tried=set()
    used=0
    offered=0
    trace=[]
    split_cap=min(32,budget//8)

    def cost(p):
        return (p.t.size,-p.probability,-len(p.t.uses),p.t.identity)

    def direct(p):
        if p.matches and p.t.uses:
            hypotheses[p.t.identity]=p

    def keep(p):
        if p is None or p.type is None:return
        direct(p)
        if p.type==sit.output_kind:
            right=mask(same(a,b)for a,b in zip(p.values,sit.target,strict=True))
            if right and right!=full:
                q=claims.get(right)
                if q is None or cost(p)<cost(q):claims[right]=p
        if p.type==BOOL:
            tests=mask(p.values)
            if tests and tests!=full:
                q=comparisons.get(tests)
                if q is None or cost(p)<cost(q):comparisons[tests]=p
        old=represented.get(p.fingerprint)
        if old is None or cost(p)<cost(old):represented[p.fingerprint]=p

    for t in leaves:
        if used==budget or stop():break
        p=sit.observe(t)
        offered+=1
        used+=1
        if p:
            p.route="observation"
            available.append(p)
            keep(p)
            tried.add(t.identity)

    def consider(frontier,options,limit,mode):
        nonlocal used,offered
        if not options or used>=limit or stop():return
        count=used
        offered+=len(options)
        if learned:
            x=sit.signals(frontier,options)
            reading=brain.read("compose",x)
            estimates=reading.p
        else:estimates=np.full(len(options),.5)
        priority=np.asarray([sum(frontier[i].t.size for i in inds)for _,inds in options])
        # Respect the relative structural size. Within similar costs use the learned ranking.
        order=np.argsort(priority-1.6*estimates,kind="stable")
        for j in order:
            if used>=limit or stop():break
            op,indices=options[j]
            t=Term(op,tuple(frontier[i].t for i in indices))
            if t.identity in tried:continue
            tried.add(t.identity)
            used+=1
            if mode=="separate situations":
                # These typed comparisons need a mask only. The full expression
                # is executed again before it can enter any proposal.
                a,b=(frontier[i].values for i in indices)
                yes=mask(map(OPS[op].run,a,b))
                if yes and yes!=full:
                    question=SimpleNamespace(t=t,probability=float(estimates[j]))
                    if yes not in comparisons or cost(question)<cost(comparisons[yes]):
                        comparisons[yes]=question
                continue
            p=realize(frontier,options[j],sit.target)
            if p is not None:
                p.route=mode
                p.probability=float(estimates[j])
                keep(p)
        trace.append(dict(step=len(trace),mode=mode,used=used-count,offered=len(options),
                           response_masks=len(claims),questions=len(comparisons),matches=len(hypotheses)))

    opts=[spec for spec in moves(available,5)if len(spec[1])<=2]
    consider(available,opts,max(1,budget-split_cap),"test partial explanations")
    # Translate relations into possible distinctions, without assignment-specific tests.
    if not hypotheses and used<budget-split_cap and not stop():
        # Keep varied operations as well as a few high-scoring representatives.
        pool=[]
        for p in sorted(represented.values(),key=cost):
            if p.t.args and p.type!=BOOL:pool.append(p)
        grouped={}
        for p in pool:grouped.setdefault(p.t.name,[]).append(p)
        pool=[p for row in itertools.zip_longest(*grouped.values())for p in row if p][:60]
        frontier=[*available,*pool]
        n=len(available)
        tests=[]
        for i,p in enumerate(frontier):
            for j in range(max(n,i+1),len(frontier)):
                q=frontier[j]
                if p.type!=q.type or not (p.t.uses or q.t.uses):continue
                if i>=n and p.t.name!=q.t.name:continue
                for op in ("equal","below","above"):
                    if OPS[op].accepts((p.type,q.type)):tests.append((op,(i,j)))
        consider(frontier,tests,budget-split_cap,"separate situations")

    if not hypotheses and used<budget and not stop():
        # Keep a bounded set of candidates for each response pattern. No truth table in deployment.
        chosen=sorted(claims.items(),key=lambda z:(-z[0].bit_count(),cost(z[1])))[:96]
        for (one,a),(two,b)in itertools.combinations(chosen,2):
            if one|two!=full:continue
            ta=full^two
            tb=full^one
            for predicate,q in comparisons.items():
                if predicate&ta==ta and predicate&tb==0:
                    left,right=a,b
                elif predicate&tb==tb and predicate&ta==0:
                    left,right=b,a
                else:continue
                t=simplify(Term("choose",(q.t,left.t,right.t)))
                confidence=float((q.probability+left.probability+right.probability)/3.)
                if t.uses and t.size<=24:
                    joins[t.identity]=(t,confidence)
            if len(joins)>4096 or stop():break
        offered+=len(joins)
        count=used
        ranked=sorted(joins.values(),key=lambda v:(v[0].size,-v[1],-len(v[0].uses),v[0].identity))
        for t,confidence in ranked:
            if used>=budget or len(hypotheses)>=solutions or stop():break
            used+=1
            p=sit.observe(t)
            if p:
                p.route="verified conditional"
                p.probability=confidence
                direct(p)
        trace.append(dict(step=len(trace),mode="verify joined outcomes",used=used-count,
                           offered=len(joins),matches=len(hypotheses)))
    winners=sorted(hypotheses.values(),key=cost)[:solutions]
    return winners,dict(evaluated=used,offered=offered,matched=len(winners),questions=len(comparisons),
               patterns=len(claims),procedures=len(joins),trace=trace,learned=learned,
               expired=stop(),ms=round(1000*(time.monotonic()-start),3))


def type_name(values):
    from .concepts import shape
    return shape(values)
