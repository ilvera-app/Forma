"""Independent counterexamples, representative inputs and conditional equivalence."""
from __future__ import annotations

from itertools import product,islice
import random

import numpy as np

from .concepts import BOOL,INT,kind,value,execute,same,Outside,Term,arg,local_changes
from .inquiry import Hypotheses
from .paths import canonical,require,key
from .targets import I64,wasm_shape


def nearby(x):
    if type(x)is int:
        return (0,-1,1,x-1,x+1,-x,2*x)
    if type(x)is float:
        return (0.,-1.,1.,x-.5,x+.5,-x)
    if type(x)is bool:
        return (not x,)
    if type(x)is str:
        return ("",x[::-1],x[1:],x[:-1],x.swapcase(),x+" ",x+x,"x")
    if type(x)is list:
        return ([],x[::-1],x[1:],x[:-1],x+x,x[:1])
    return ()


def interventions(sit,limit=60):
    """Apply input changes, never invent a corresponding desired answer."""
    seen={canonical(r) for r in sit.rows}
    def ideas():
        for j in range(8):
            for row in sit.rows[:8]:
                for i,x in enumerate(row):
                    batch=nearby(x)
                    if j<len(batch):
                        yield (*row[:i],batch[j],*row[i+1:])
                    if j==0:
                        for k in range(i):
                            if type(row[k])==type(x):
                                alt=list(row)
                                alt[i],alt[k]=alt[k],alt[i]
                                yield tuple(alt)
        for row in islice(product(*sit.columns),192):
            yield row
    out=[]
    for row in ideas():
        try:
            k=canonical([value(x)for x in row])
        except ValueError:
            continue
        if k not in seen:
            out.append(row)
            seen.add(k)
            if len(out)==limit:
                break
    return out


def grid(types,radius=4,limit=4096):
    length=1
    dims=[]
    for t in types:
        if t==BOOL:
            axis=(False,True)
        elif t==INT:
            axis=range(-radius,radius+1)
        else:
            return []
        length*=len(axis)
        if length>limit:
            return []
        dims.append(axis)
    return list(product(*dims))


def guide(sit,plans,mind,control,mode="shared",maximum=4):
    """Query selection. This is hypothetical disagreement, never an executed result."""
    if len(plans)<2:
        return []
    inputs=interventions(sit)
    results=[]
    for row in inputs:
        effects=[execute(p,[row])for p in plans]
        sizes=len({key(v)for v in effects})
        if sizes<2:
            continue
        results.append((row,effects,sizes))
    if not results:
        return []
    # Include every distinct predicted outcome as a possible observation.
    options=[]
    ids=[]
    for j,(row,out,n) in enumerate(results):
        for v in sorted(set(key(q)for q in out)):
            options.append([int(key(t)==v)for t in out])
            ids.append(j)
    worlds=Hypotheses(np.asarray(options,dtype="uint8"))
    choices=[]
    while len(choices)<maximum and worlds.remaining.any():
        i,score=worlds.next(mind,mode,drive=control["verify"])
        j=ids[i]
        row,out,n=results[j]
        choices.append(dict(call=list(row),estimated=[q[0] if q else None for q in out],
                       alternatives=n,predicted_value=score,measured=None,source="simulation"))
        worlds.remaining[np.array(ids)==j]=False
    return choices


def arithmetic(t,variables,z):
    if t.name=="literal":
        return z.BoolVal(t.atom) if type(t.atom)is bool else z.IntVal(t.atom)
    if t.name=="input":
        return variables[t.atom]
    a=[arithmetic(c,variables,z) for c in t.args]
    n=t.name
    if n=="choose":
        return z.If(*a)
    if n=="negate":
        return -a[0]
    if n=="magnitude":
        return z.If(a[0]<0,-a[0],a[0])
    if n=="invert":
        return z.Not(a[0])
    left,right=a
    return {"combine":lambda:left+right,"difference":lambda:left-right,"product":lambda:left*right,
            "smaller":lambda:z.If(left<right,left,right),"larger":lambda:z.If(left>right,left,right),
            "equal":lambda:left==right,"different":lambda:left!=right,"below":lambda:left<right,
            "above":lambda:left>right,"at_least":lambda:left>=right,"at_most":lambda:left<=right,
            "both":lambda:z.And(left,right),"either":lambda:z.Or(left,right)}[n]()


def distinguish(a,b,types,bound=10**4,timeout=240):
    """Try to refute equivalence of two relations over bounded integer inputs.

    This compares the mathematical concept expressions. A successful equality
    check has no bearing on the user's intention or the compiled implementation.
    """
    import z3
    claim=dict(a=a.identity,b=b.identity,bound=bound,types=list(types),
               domain="mathematical expressions with all intermediates inside signed 64-bit range")
    try:
        require(bound>=1 and bound<=10**12 and all(t in (INT,BOOL)for t in types),"Domain",Outside)
        for t in (a,b):
            require(t.uses.issubset(range(len(types))) and t.depth<20 and t.size<65,"Expression type",Outside)
            from .targets import repetitions
            require(repetitions(t)<2048,"Expression budget",Outside)
        ta=wasm_shape(a,types)[0]
        tb=wasm_shape(b,types)[0]
        require(ta==tb,"Incompatible outcomes",Outside)
    except Outside:
        return dict(**claim,result="unsupported")
    variables=[z3.Int(f"r{i}") if t==INT else z3.Bool(f"r{i}") for i,t in enumerate(types)]
    engine=z3.Solver()
    engine.set(timeout=timeout)
    limits=[]
    for v,t in zip(variables,types):
        if t==INT:
            engine.add(-bound<=v,v<=bound)
    for part in [*a.parts(),*b.parts()]:
        v=arithmetic(part,variables,z3)
        if z3.is_int(v):
            limits.extend((v<I64[0],v>I64[1]))
    engine.push()
    engine.add(z3.Or(*limits))
    overflow=engine.check()
    engine.pop()
    if overflow!=z3.unsat:
        return dict(**claim,result="overflow possible" if overflow==z3.sat else "unknown")
    left,right=arithmetic(a,variables,z3),arithmetic(b,variables,z3)
    engine.add(left!=right)
    result=engine.check()
    if result==z3.unknown:
        return dict(**claim,result="unknown")
    if result==z3.unsat:
        return dict(**claim,result="equivalent within bound")
    model=engine.model()
    row=[model.evaluate(v,model_completion=True) for v in variables]
    case=[z3.is_true(v) if z3.is_bool(v) else v.as_long()for v in row]
    x,y=a.solve(case),b.solve(case)
    require(not same(x,y),"Solver witness failed replay")
    return dict(**claim,result="distinct",input=case,outputs=[x,y],wanted=None)


def dream(recipe,control,seed):
    """Offer a new intervention on a remembered relationship. Do not assign truth."""
    t=Term.read(recipe["relation"])
    options=[c for c in local_changes(t,[arg(i)for i in range(len(recipe["roles"]))])
             if c.uses and c.size<26 and c.identity!=t.identity]
    if not options:
        return None
    r=random.Random(seed)
    r.shuffle(options)
    types=[a["kind"]for a in recipe["roles"]]
    domain=grid(types,2,128)
    best=None
    for idea in options[:min(len(options),12+int(control["exploration"]*32))]:
        for row in domain:
            x,y=execute(t,[row]),execute(idea,[row])
            if x and y and type(x[0]) is type(y[0]) and not same(x[0],y[0]):
                return dict(origin="imagined",parent=t.identity,alternative=idea.code,intervention=row,
                            outcomes=[x[0],y[0]],measured=None,permission=None)
        if not best:
            best=dict(origin="imagined",parent=t.identity,alternative=idea.code,intervention=None,
                      outcomes=None,measured=None,permission=None)
    return best
