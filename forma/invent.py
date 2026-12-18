"""Learn an ordinary concept from intermediate values, then erase every intervention.

The same set encoder, primitive operations and role translation used for
a whole request can now address a state deep inside a failing function.
"""
from __future__ import annotations

import ast
from collections import Counter
import math
import time
import numpy as np

from . import lab,imagine,python_edge
from .amend import Edit,validate,functional_equal
from .concepts import Term,arg,literal,shape,kind,execute,simplify,same
from .instrument import Observer,FAILURES
from .joint import Joint
from .paths import canonical,digest,key,require
from .requirements import examine

TREATMENTS=("shared","literal","random")


def inferred(sit):
    """Infer a short linear map over the varying inputs when extra rows can refute it."""
    if not all(type(y)is int and abs(y)<1<<38 for y in sit.target):return
    columns=[j for j,c in enumerate(sit.columns)if all(type(x)is int and abs(x)<1<<38 for x in c)
             and len(set(c))>1]
    if not columns or len(columns)>8:return
    xs=[tuple(r[j]for j in columns)for r in sit.rows]
    if len(set(xs))<len(columns)+3:return
    A=np.array([(*r,1)for r in xs],dtype="d")
    y=np.asarray(sit.target,dtype="d")
    try:
        w,residuals,rank,singular=np.linalg.lstsq(A,y,rcond=None)
    except np.linalg.LinAlgError:return
    if rank!=A.shape[1]or not np.isfinite(w).all():return
    if max(abs(w))>16.0001 or max(abs(w-w.round()))>1.e-6:return
    terms=[]
    for a,b in zip(w.round().astype(int)[:-1],columns):
        a=int(a)
        if a==0:continue
        s=arg(b)
        if abs(a)!=1:s=Term("product",(s,literal(abs(a))))
        terms.append((a,s))
    if not terms:return
    if round(w[-1]):terms.append((round(w[-1]),literal(abs(round(w[-1])))))
    expression=None
    for v,s in terms:
        if expression is None:expression=s if v>0 else Term("negate",(s,))
        else:expression=Term("combine" if v>0 else "difference",(expression,s))
    predicted=execute(expression,sit.rows)
    if predicted and all(same(v,y)for v,y in zip(predicted,sit.target)):return expression


def observed(node,names):
    try:
        t=python_edge._lower(node,{n:arg(i)for i,n in enumerate(names)})
        if t.size<=24:return t
    except FAILURES:return None


def valid_site(site):
    # Avoid erasing a procedure call or a write while replacing its value.
    for n in ast.walk(site.node):
        if isinstance(n,(ast.Await,ast.Yield,ast.YieldFrom,ast.NamedExpr,ast.Lambda,ast.GeneratorExp)):return False
        if isinstance(n,ast.Call):
            if not isinstance(n.func,ast.Name)or n.func.id not in set(python_edge.CALL.values()):return False
    return True


def sample(program,site,names,rows):
    require(valid_site(site),"Effectful expression")
    require(len({key(row)for row,y in rows})>=2 and len({key(y)for row,y in rows})>=2,
            "No varying evidence")
    situation=imagine.Situation(rows)
    require(situation.output_kind and all(shape(c)for c in situation.columns),"Incompatible examples")
    source=observed(site.node,names)
    return situation,source


def discover(mind,situation,source,method,limit):
    seed=int(situation.source[:8],16)
    # A numerical interpolation must still survive exact execution.
    line=inferred(situation)
    used=int(line is not None)
    experiment=imagine.propose(mind,situation,source,(),budget=limit-used,depth=4,width=17,
                   seed=seed,method=method,max_matches=16)
    options=[]
    if line:options.append((line,"linear observation"))
    for m in experiment.matches:
        t=simplify(m.t)
        if t.uses and t.size<=26:options.append((t,m.route))
    # A short explanation remains preferable to a gratuitous rewrite of the same observations.
    if method=="shared"and options:
        previous=source.uses if source else set()
        def score(item):
            i,(t,route)=item
            assumption=len(t.uses-set(previous)) if previous else 0
            return (.46*math.log2(1+t.size)+.05*assumption+.26*i/len(options),i)
        options=[v for i,v in sorted(enumerate(options),key=score)]
    if method=="literal":options.sort(key=lambda t:(t[0].size,t[0].depth,t[0].identity))
    if method=="random":np.random.default_rng(seed).shuffle(options)
    return options,dict(used=experiment.evaluated+used,offered=experiment.offered+used,
           derived=len(options),stop=experiment.reason,learned=method=="shared",linear=bool(line))


def blocked(program):
    # Conservative avoidance of shadowed builtins, including imports and sibling definitions.
    symbols=set(program.bindings)
    tree=lab.limits(program.body,program.target.name)
    symbols.update(x.name for x in tree.body if isinstance(x,ast.FunctionDef))
    symbols.update(x.asname or x.name for x in ast.walk(tree)if isinstance(x,ast.alias))
    return symbols


def realization(program,site,names,t,hypothesis,restrictions,requirements,bindings):
    require(not python_edge.used_builtins(t)&restrictions,"Shadowed operation")
    text=python_edge.render(t,names)
    require(len(text.encode())<=250 and text!=site.original and "\n"not in text,"Large or unchanged")
    edit=Edit(site.first,site.last,site.node.lineno,site.original,text,"sibling",site.node,.8+.03*t.size)
    updated=validate(program.body,edit)
    require(not functional_equal(program.body,updated),"No change")
    tree=lab.limits(updated,program.target.name)
    function=next(f for f in tree.body if isinstance(f,ast.FunctionDef)and f.name==program.target.name)
    tests=examine(ast.unparse(function),requirements,bindings)
    require(tests["permitted"],"Outside request")
    outcome=digest(updated.encode())
    explanation=dict(change=edit.brief(),state=site.summary(),relation=t.code,roles=names,proposal=hypothesis,
            candidate=outcome,conditions=tests)
    return edit,updated,explanation


def candidates(o,puzzles,mind,method,*,material=16,limits=256,requirements=(),bindings=(),preserve=None):
    require(method in TREATMENTS and 1<=material<=16 and 16<=limits<=256,"Unknown intervention budget")
    blocked_names=blocked(o.program)
    records=[]
    groups=[]
    for site,names,rows in sorted(puzzles,key=lambda p:p[0].role=="result")[:3]:
        note=dict(place=site.position,variables=names,examples=key(rows),states=len(rows))
        records.append(note)
        try:
            sit,original=sample(o.program,site,names,rows)
            candidates,diagnostic=discover(mind,sit,original,method,limits)
            note.update(diagnostic)
        except FAILURES as error:
            note["stop"]=str(error)[:120]
            continue
        options=[]
        for t,origin in candidates:
            try:
                pair=realization(o.program,site,names,t,origin,blocked_names,requirements,bindings)
                if preserve and not preserve(pair[0]):continue
                options.append(pair)
            except FAILURES:continue
        groups.append(options)
    found={}
    for i in range(16):
        for group in groups:
            if len(group)<=i:continue
            candidate=group[i]
            found.setdefault(candidate[2]["candidate"],candidate)
            if len(found)==material:return records,found
    return records,found


def inspect(source,target,rows,*,prior=None,typed=False,mind=None,methods=("shared",),requirements=(),
            bindings=(),preserve=None,limit=256,extra=None):
    """Learn a possible expression. Only unmodified guest execution can verify it on known calls."""
    require(0<len(rows)<=128 and methods and len(set(methods))==len(methods),"Invalid problem")
    start=time.monotonic()
    mind=mind or Joint()
    calls,expected=[x for x,y in rows],[y for x,y in rows]
    if prior is None:
        (initial,),base=lab.execute([source],target,calls,mode="exact",exact_types=typed)
        prior=initial.summary()
    require(prior["source"]==digest(source.encode())and prior["input"]==key(calls)and
            prior["target"]==target and prior["producer"]["mode"]=="exact"and
            bool(prior["producer"].get("encoding"))==typed,"Different observation")
    require(len(prior["observed"])==len(rows),"Missing reference measurements")
    ordered={}
    options={}
    hypotheses={}
    failures=None
    measurement={}
    try:
        observer=Observer(source,target,rows,typed)
        bad=observer.original(prior["observed"])
        require(bad,"Public observations already agree")
        puzzles=observer.propose(bad)
        measurement=observer.receipt()
        for method in methods:
            records,found=candidates(observer,puzzles,mind,method,requirements=requirements,
                 bindings=bindings,preserve=preserve,limits=limit)
            hypotheses[method]=records
            ordered[method]=list(found)
            options.update(found)
    except FAILURES as e:
        failures=str(e)[:160]
    for m in methods:ordered.setdefault(m,[])
    if extra is not None:
        require(len(extra)<=16,"Comparison budget")
        ordered["more"]=list(extra)
        options.update(extra)
    verified={}
    checks={}
    costs={}
    if options:
        versions=[p[1]for p in options.values()]
        logs,costs=lab.execute(versions,target,calls,mode="exact",exact_types=typed,size=8)
        for tag,r in zip(options,logs,strict=True):
            require(r.source==tag and r.calls==calls,"Detached result")
            checks[tag]=r.summary()
            if r.matched(expected):
                verified[tag]=options[tag]
    selected={m:next((h for h in values if h in verified),None)for m,values in ordered.items()}
    elapsed=round(1000*(time.monotonic()-start),3)
    return dict(observed=measurement,problem=failures,methods=ordered,experiments=hypotheses,
                options={h:z[2]for h,z in options.items()},checks=checks,selected=selected,
                costs=costs,elapsed=elapsed,model=mind.identity,permission=None),verified
