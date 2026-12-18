"""A fallible self-model for candidate programs. All inputs precede any new measurement.

A property of the evidence is not an entitlement to act. A false forecast can
only be recognized through the held behavior of a separate implementation.
"""
from __future__ import annotations

from collections import Counter
import itertools,math
from functools import lru_cache
import numpy as np

from .concepts import BOOL,TEXT,INT,ITEMS,REAL,Term,kind,execute,same,shape,Outside
from .imagine import Situation,relation,summary,logsize
from .paths import key,canonical,require,sha,read,MODELS
from .probe import candidate_table
from .reason import interventions

TYPES=INT,REAL,BOOL,ITEMS,TEXT


def information(values):
    counts=Counter(canonical(x)for x in values)
    return sum(-n/len(values)*math.log(n/len(values))for n in counts.values())


def variety(values):
    return len(set(map(canonical,values)))


def known(t,xs):
    return tuple(execute(t,[x])for x in xs)


def coverage(t,rows,moves):
    """Count components with constant behavior and previously unseen internal effects."""
    data=[]
    for q in t.parts():
        if not q.args or 14 in q.uses or 15 in q.uses:continue
        vs=known(q,rows)
        unique=set(canonical(v)for v in vs)
        more=known(q,moves)
        data.append([len(unique)==1,any(v is None for v in vs),
            sum(canonical(v)not in unique for v in more)/max(1,len(more)),
            sum(v is None for v in more)/max(1,len(more))])
    return np.mean(data,axis=0).tolist()if data else [0.]*4


def strands(values):
    return tuple(canonical(v)for v in values)


def signature(t):
    parts=list(t.parts())
    literals=[q.atom for q in parts if q.name=="literal"]
    return [t.size,t.depth,len(t.uses),len(parts)-len({q.identity for q in parts}),
          len(set(v.name for v in parts)),len(literals),sum(type(v)is str for v in literals),
          sum(type(v)is int and abs(v)>1 for v in literals),
          sum(not v for v in literals),sum(v.name=="input"for v in parts),
          sum(v.name in ("choose","keep_each","map_each","history","from_first","accumulate")for v in parts),
          sum(v.name in ("interface","item","prefix","suffix")for v in parts),
          sum(v.name in ("extent","total","count","least","greatest","some","every")for v in parts)]


def diversity(values,focus):
    if not values:return [0.]*7
    tokens=strands(values)
    ranks=Counter(tokens)
    total=len(values)
    majority=max(ranks.values())
    return [len(ranks)/total,information(values),1.-majority/total,
            1.-ranks[tokens[focus]]/total,sum(v is None for v in values)/total,
            values[focus]is None,any(x is None for x in values)]


def separation(row,seen):
    """How far this intervention moves the supplied arguments away from earlier evidence."""
    records=[]
    for x in seen:
        raw=[0.]*9
        for a,b in zip(row,x,strict=True):
            raw[0]+=not same(a,b)
            raw[1]+=type(a)is not type(b)
            raw[2]+=abs(logsize(a)-logsize(b))
            raw[3]+=bool(a)!=bool(b)
            if type(a)in (list,str)and type(a)is type(b):
                raw[4]+=abs(len(a)-len(b))
                raw[5]+=len(a)==len(b)
                aset,bset=set(map(canonical,a)),set(map(canonical,b))
                raw[6]+=len(aset-bset)/max(1,len(aset))
                raw[7]+=len(bset-aset)/max(1,len(bset))
                raw[8]+=same(a,b[:len(a)])or same(b,a[:len(b)])
        records.append([v/len(row)for v in raw])
    d=np.asarray(records,dtype="d")
    return [*d.min(0).tolist(),*d.mean(0).tolist()]


def represent(sit,terms,confidence,requests,*,active=0):
    """A fixed-size description of support and possible failures for each program."""
    require(terms and len(terms)==len(confidence) and len(terms)<=64 and requests and
             all(len(u)==sit.input_n for u in requests),"Missing comparison")
    observed=len(sit.rows)
    alternatives=interventions(sit,16)
    if not alternatives:alternatives=list(sit.rows)
    probes=candidate_table(alternatives,terms)
    assert probes
    public=candidate_table(requests,terms)
    signature_counts=Counter(tuple(map(canonical,vals))for vals in zip(*probes))
    prompts=[separation(x,sit.rows)for x in requests]
    def features(j,t):
        vals=tuple(row[j]for row in probes)
        accepted=[v for v in vals if v is not None]
        mass=signature_counts[strands(vals)]
        matrix=np.array([diversity(row,j)for row in probes],dtype="d")
        x=[observed, sit.input_n,*[float(sit.output_kind==k)for k in TYPES],
           *[sum(shape(c)==k for c in sit.columns)/sit.input_n for k in TYPES],
           variety(sit.target),information(sit.target),len(terms),len(signature_counts),
           len(t.uses)/sit.input_n,*signature(t),*coverage(t,sit.rows,alternatives),
           confidence[j],confidence[j]-max(confidence),j/(1+len(terms)),mass/len(terms),
           mass==max(signature_counts.values()),variety(accepted)/max(1,len(accepted)),
           *matrix.mean(0).tolist(),*matrix.max(0).tolist()]
        # A proposed effect can differ from other hypotheses or extrapolate beyond known outcomes.
        flags=[]
        targets=strands(sit.target)
        for q,predictions in enumerate(public):
            v=predictions[j]
            y=canonical(v)
            peers=[same(v,c) for c in requests[q]]
            response=[v is None,y in targets,y not in targets and v is not None,
                     bool(v),sum(peers),v is not None and kind(v)==sit.output_kind]
            if v is not None:
                close=relation((v,)*len(sit.target),sit.target)
            else:close=(0.,)*12
            flags.append([*prompts[q],*diversity(predictions,j),*response,*close])
        a=np.asarray(flags,dtype="d")
        # A caller can see the available inputs, never the missing labels.
        x.extend(a[:,18:].mean(0))
        x.extend(a[:,18:].max(0))
        return x,flags
    evidence,questions=zip(*(features(j,t)for j,t in enumerate(terms)))
    facts=np.asarray(evidence,dtype="d")
    facts=np.sign(facts)*np.log1p(np.minimum(1e6,abs(facts)))
    calls=np.asarray(questions,dtype="d")
    calls=np.sign(calls)*np.log1p(np.minimum(1e6,abs(calls)))
    central=calls-calls.mean(axis=1,keepdims=True)
    by_call=np.concatenate([calls,central,np.repeat(facts[:,None,:],len(requests),1)],axis=2)
    require(np.isfinite(facts).all()and np.isfinite(by_call).all(),"Unrepresentable self-assessment")
    return facts,by_call,public


def sigmoid(v):return 1./(1.+np.exp(-np.clip(v,-30,30)))


def normals(x):
    return x.mean(0),np.maximum(.15,x.std(0))


def fit_risk(x,y,weight,penalty=32.):
    """A convex logistic head on the available evidence. Parameters are ordinary arrays."""
    from scipy.optimize import minimize
    x=np.asarray(x,dtype="d")
    y=np.asarray(y,dtype="d")
    weight=np.asarray(weight,dtype="d")
    mu,scale=normals(x)
    z=np.clip((x-mu)/scale,-5.,5.)
    z=np.column_stack([z,np.ones(len(x))])
    require(len(x)==len(y)==len(weight)and len(set(y))==2,"No credible supervision")
    reg=np.r_[np.ones(z.shape[1]-1)*penalty,.1]
    def loss(w):
        scores=z@w
        part=weight@(np.logaddexp(0,scores)-scores*y)
        slope=z.T@(weight*(sigmoid(scores)-y))
        return float(part+.5*w@(reg*w)),slope+reg*w
    result=minimize(loss,np.zeros(z.shape[1]),method="L-BFGS-B",jac=True,options=dict(maxiter=120))
    require(result.success,"Risk training failed")
    return dict(mean=mu,scale=scale,weight=result.x[:-1],intercept=result.x[-1])


def predict(data,x):
    return sigmoid(np.clip((x-data["mean"])/data["scale"],-5.,5.)@data["weight"]+data["intercept"])


def result(weights,facts,calls):
    def group(tag,v):
        params={a.removeprefix(tag):b for a,b in weights.items()if a.startswith(tag)}
        return predict(params,v)
    return group("risk_",facts),group("observe_",calls)
