"""Reuse or recombine earlier action fragments, bound by observations and cost.

The search never invents data labels. Its internal suggestions are expanded
to ordinary terms and rerun on every original example at acceptance time.
"""
from __future__ import annotations

from collections import Counter
import itertools,math,time

from .concepts import Term,INT,BOOL,REAL,TEXT,ITEMS,arg,execute,literal,same,shape,simplify
from .imagine import Point,Search,relation
from .meaning import index,signature
from .paths import key,canonical,require

BINDERS={"map_each","keep_each","history","accumulate","from_first"}


def no_bind(t):return not any(q.name in BINDERS for q in t.parts())


def under(t,values):
    if not no_bind(t)and any(not no_bind(v)for v in values):return None
    if sum(values[i].size for i in t.uses)+t.size>58:return None
    q=t.substitute(values)
    if q.size>58 or q.depth>14:return None
    return q


def aligned(column,others,target):
    """Infer an element-level subproblem when the observed lengths permit one."""
    kind=shape(target)
    if kind not in (TEXT,ITEMS):return
    if not all(type(a)in (list,str)and len(a)<=512 for a in column):return
    x=[v for a in column for v in a]
    if len(x)<4 or len({key(v)for v in x})<2:return
    opts=[tuple(x)]
    for c in others:
        opts.append(tuple(v for a,v in zip(column,c,strict=True)for _ in a))
    if all(len(a)==len(b)for a,b in zip(column,target)):
        yield "map_each",opts,tuple(v for b in target for v in b),kind
    elif all(len(a)>=len(b)for a,b in zip(column,target)):
        labels={}
        for a,b in zip(column,target):
            # Reject if a repeated input could be both retained and removed.
            remain=0
            for v in a:
                keep=remain<len(b)and same(v,b[remain])
                if keep:remain+=1
                token=canonical(v)
                if token in labels and labels[token]!=keep:return
                labels[token]=keep
            if remain!=len(b):return
        yield "keep_each",opts,tuple(labels[canonical(v)]for v in x),kind


def elements(model,slots,columns,target,mode,cap):
    for j,c in enumerate(columns):
        inputs=[k for k in range(len(columns))if k!=j and shape(columns[k])in (INT,BOOL,TEXT,REAL)]
        for op,values,labels,out in aligned(c,[columns[k]for k in inputs],target):
            picks=range(len(labels))if len(labels)<96 else [q*(len(labels)-1)//95 for q in range(96)]
            options=model.options([tuple(v[p]for p in picks)for v in values],tuple(labels[p]for p in picks),mode,cap=cap)
            args=[arg(14),*[slots[k]for k in inputs]]
            for score,i,roles in options:
                if 0 not in roles or not no_bind(model.terms[i]):continue
                q=under(model.terms[i],[args[v]for v in roles])
                if q is None:continue
                term=Term(op,(slots[j],q))
                if out==TEXT:term=Term("join",(literal(""),term))
                yield term,"aligned "+op


def guesses(model,slots,columns,target,mode,cap,*,must=None):
    if cap<=0:return
    options=model.options(columns,target,mode,cap=cap)
    for score,i,roles in options:
        if must is not None and must not in roles:continue
        term=under(model.terms[i],[slots[j]for j in roles])
        if term is not None:yield term,"measured effect"


def changed(model,slots,columns,*,cap,mode):
    """Try earlier relation fragments as possible new coordinates for a subproblem."""
    offers=model.inputs(columns,cap=cap*3)
    if mode=="random":
        import random
        random.Random(key(columns)).shuffle(offers)
    for score,i,roles in offers:
        q=under(model.terms[i],[slots[j]for j in roles])
        if q is not None:yield q,"intermediate effect"


def order(p):
    return p.t.size,p.t.depth,-len(p.t.uses),p.t.identity


def solve(sit,*,budget=420,mode="effects",model=None,deadline=None,solutions=6,compose=True,used=None,observations=None):
    require(mode in ("effects","types","frequency","random")and 1<=budget<=10000,"Invalid retrieval policy")
    start=time.monotonic()
    stop=lambda:deadline is not None and time.monotonic()>deadline
    bank=model or index()
    leaves=[arg(i)for i in range(sit.input_n)]
    evaluated=set(used or ())
    asked=Counter()
    offers=Counter()
    successes=Counter()
    answers={}
    before=set()
    middle=[]
    evidence=[]
    n=0

    def examine(item,origin):
        nonlocal n
        offers[origin]+=1
        if n>=budget or item.identity in evaluated:return
        evaluated.add(item.identity)
        asked[origin]+=1
        n+=1
        values=execute(item,sit.rows)
        if values is None:return
        stamp=key(values)
        if stamp not in before and shape(values)and len(set(map(canonical,values)))>=2:
            before.add(stamp)
            middle.append((item,values))
        if not all(same(v,w)for v,w in zip(values,sit.target,strict=True)):return
        compact=simplify(item)
        if not compact.uses:return
        candidate=Point(compact,values,sit.target)
        candidate.route=origin
        candidate.probability=.5
        answers[compact.identity]=candidate
        successes[origin]+=1

    def consume(generator,limit,rename=None):
        for item,origin in generator:
            if stop()or n>=limit or len(answers)>=solutions:break
            examine(item,rename or origin)

    for k,c in zip(leaves,sit.columns,strict=True):
        before.add(key(c))
        if n<budget and not stop():examine(k,"input")
    direct=budget if not compose else max(1,budget*2//5)
    consume(guesses(bank,leaves,sit.columns,sit.target,mode,direct),direct)
    if compose and not stop()and n<budget and len(answers)<solutions:
        allowance=min(72,max(4,(budget-n)//6))
        consume(elements(bank,leaves,sit.columns,sit.target,mode,allowance),n+allowance)
        extra=min(122,max(3,(budget-n)//4))
        consume(changed(bank,leaves,sit.columns,cap=extra,mode=mode),min(budget,n+extra))
        # Prefer intermediates with simpler descriptions and some correspondence.
        def preference(v):
            term,values=v
            match=relation(values,sit.target)
            return (-match[0]-.55*match[1]+.28*math.log(1+term.size),term.size,term.identity)
        candidates=sorted(middle,key=preference)[:min(64,2+budget//6)]
        if mode=="random":
            import random
            random.Random(sit.source).shuffle(candidates)
        first=0
        for j,(inter,values)in enumerate(candidates):
            if n>=budget or stop()or len(answers)>=solutions:break
            quota=min(48,max(2,math.ceil((budget-n)/max(1,len(candidates)-j))))
            slots=[inter,*leaves]
            columns=(values,*sit.columns)
            cap=quota*(3 if len(slots)<=4 else 6)
            stream=guesses(bank,slots,columns,sit.target,mode,cap,must=0)
            consume(stream,min(budget,n+quota),"composed effects")
            first+=1
        if not stop()and len(answers)<solutions and n<budget:
            consume(guesses(bank,leaves,sit.columns,sit.target,mode,budget),budget)
    if observations is not None:
        observations.extend((t,v)for t,v in middle if shape(v)==INT)
    matches=sorted(answers.values(),key=order)
    report=dict(weights=bank.id,mode=mode,asked=dict(asked),offered=dict(offers),matches=dict(successes),
                distinct_intermediates=len(middle),elapsed_ms=round(1000*(time.monotonic()-start),3))
    return Search(matches,[],[report],n,sum(offers.values()),"time"if stop()else "observed effects"if matches
                  else "no matching effect",len(middle)+len(matches))
