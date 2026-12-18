"""Learn which intervention might repair an observed failure.

The observation frame contains only the current broken version, measurements
on visible inputs, and a proposed repair. It cannot read teacher metadata.
"""
from __future__ import annotations

import ast
from collections import Counter
import math
from functools import lru_cache

import numpy as np
from .amend import Program
from . import lab
from .mind import Mind,features
from .paths import key,canonical,require,sha,read,MODELS

KINDS=(type(None),bool,int,float,str,list,dict)
STOPS=("TypeError","ValueError","ZeroDivisionError","IndexError","KeyError","NameError",
       "UnboundLocalError","RecursionError","_Over","AttributeError")


def numeric(x):
    if type(x)in (str,tuple,list,dict):
        return math.log1p(len(x))
    if type(x)in (int,float):
        return math.copysign(math.log1p(abs(x)),x)
    return 0.


def unit(features):
    return [float(v)for v in features]


def delta(a,b):
    if type(a)in (float,int)and type(b)in(float,int):
        return [float(a<b),float(a>b),float(abs(a-b)==1),
                float(a==-b),abs(numeric(a)-numeric(b)),float(a*b<0)]
    if type(a)in (str,list)and type(a)is type(b):
        return [float(len(a)<len(b)),float(len(a)>len(b)),float(abs(len(a)-len(b))==1),
                float(a==b[::-1]),abs(numeric(a)-numeric(b)),
                sum(lab.equal(x,y)for x,y in zip(a,b))/max(len(a),len(b),1)]
    return [0.]*6


def facts(trace,expected):
    require(len(trace.calls)==len(trace.results)==len(expected)and expected,"Trace incomplete")
    bad=[]
    for args,observed,target in zip(trace.calls,trace.results,expected,strict=True):
        actual=observed["value"]
        if observed["ran"] and lab.equal(actual,target):continue
        row=[*unit(type(actual)is t for t in KINDS),*unit(type(target)is t for t in KINDS),
             *unit(observed["error"]==e for e in STOPS),float(not observed["ran"]),
             *delta(actual,target),numeric(actual),numeric(target),float(bool(actual)),float(bool(target)),
             float(type(actual)is type(target)),len(args),float(any(lab.equal(x,target)for x in args)),
             float(any(lab.equal(x,actual)for x in args)),float(target==1),float(target==0),
             float(actual==1),float(actual==0),math.log1p(observed["effort"])]
        bad.append(row)
    if not bad:return np.zeros(44,dtype="f")
    return np.mean(np.asarray(bad,dtype="f"),axis=0)


def trace_lines(trace,expected,line,seen):
    visible=[]
    for q,correct in zip(trace.results,trace.flags(expected)):
        counts={int(k):v for k,v in q["lines"].items()}
        n=counts.get(line,0)
        high=max(counts,default=0)
        visible.append([int(correct),n>0,math.log1p(n),n/max(1,sum(counts.values())),
                        float(n>0 and line==high),float(high>=line),abs(high-line),int(n==1),
                        n/max(1,max(counts.values(),default=1)),int(n>0 and q["error"]is not None)])
    z=np.asarray(visible,dtype="f")
    bad=z[:,0]==0
    def mean(y):
        return y.mean(0) if len(y) else np.zeros(z.shape[1])
    fail=mean(z[bad])
    ok=mean(z[~bad])
    return np.r_[fail,ok,fail[1:6]-ok[1:6],float(seen)]


def describe(program,trace,expected,candidates):
    require(candidates and trace.source==digest_code(program.body),"Different program")
    common=facts(trace,expected)
    nodes=[c.action for c in candidates]
    detail=program.matrix(nodes)
    failed=lab.coverage(trace,expected)
    profile={}
    rows=[]
    for n,item in enumerate(candidates):
        a=item.action
        u=a.node
        while u is not None and not isinstance(u,ast.stmt):
            # Candidate graphs may have been reconstructed. Semantic addresses identify the line.
            u=program.parent.get(u)
        line=a.line if a.line in failed["lines"]else getattr(u,"lineno",a.line)
        if line not in profile:
            profile[line]=trace_lines(trace,expected,line,item.reached)
        suffix=[a.cost,item.prior,item.suspicion,int(a.old.isidentifier()),int(a.new.isidentifier()),
             int(item.reached),len(trace.results),failed["failing"],failed["failing"]/len(trace.results),
             int(a.rule=="operator")*item.suspicion,int(a.rule=="name")*item.suspicion,
             int(a.rule=="constant")*item.suspicion]
        rows.append(np.r_[item.coordinates,common,profile[line],suffix,detail[n,:15],
                          detail[n,115:130],detail[n,130:145]])
    return features(np.asarray(rows,dtype="f"))


def digest_code(text):
    from .paths import digest
    return digest(text.encode())


@lru_cache(maxsize=1)
def decoder():
    f=MODELS/"consequences.npz"
    model=Mind(f)
    require(read(f.with_suffix(".json"))["weights"]==model.identity,"Changed causal reader")
    return model
