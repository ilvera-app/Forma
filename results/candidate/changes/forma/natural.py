"""A learned distribution over changes, separated from the examples that judge them."""
from __future__ import annotations

import ast
from bisect import bisect_left
from collections import Counter
import difflib
from functools import lru_cache
import keyword
import math
import re

import numpy as np

from . import schema
from .amend import Program
from .mind import Mind
from .paths import key,read,sha,MODELS,require
from .project import parse_python


@lru_cache(maxsize=16384)
def plain(token):
    if token.isidentifier():
        return token if keyword.iskeyword(token) or token in schema.ALLOWED or token in ("print","input") else "$"
    if token.isnumeric():
        return token if token in ("0","1","2","3","10") else "#"
    if token.startswith(("'",'"')):return "str"
    return token


def group(raw):
    return tuple(map(plain,raw))


def delta(a,b):
    front=0
    stop=min(len(a),len(b))
    while front<stop and a[front]==b[front]:front+=1
    end=0
    while end<stop-front and a[-end-1]==b[-end-1]:end+=1
    return a[:front],a[front:len(a)-end],b[front:len(b)-end],a[len(a)-end:]


def shift(left,old,new,right):
    prior=" ".join(old)
    now=" ".join(new)
    a=prior+" → "+now
    rev=now+" → "+prior
    x=left[-1] if left else "_"
    y=right[0] if right else "_"
    around=" ".join([x,y])
    return (a,rev, "<"+prior,">"+now,x+" :"+a,a+": "+y,around+":"+a,
            x+" v "+prior,prior+" v "+y,"within "+around,"within "+around+":"+prior)


def neighborhood(left,words,right):
    """Four concrete neighborhoods around each site. A name is a role, never an identity."""
    context=left[-2:]+words+right[:2]
    first=len(left[-2:])
    last=first+len(words)
    return (
        " ".join(context[max(0,first-1):first+2]),
        " ".join(context[max(0,last-2):last+1]),
        " ".join(context[:min(first+len(words)+2,5)]),
        " ".join(context[max(0,len(context)-5):])
    )


def teach(samples):
    """Estimate frequencies of transitions and context from the allowed problems only."""
    frequency=Counter()
    environment=Counter()
    pairs=0
    symbols=0
    for problem,earlier,later in samples:
        if not (earlier and later):continue
        a,b=parse_python(earlier),parse_python(later)
        if not (a and b):continue
        try:
            old=tuple(schema.TOKEN.findall(ast.unparse(a)))
            new=tuple(schema.TOKEN.findall(ast.unparse(b)))
        except (ValueError,TypeError,SyntaxError,RecursionError):continue
        start,removed,added,end=delta(old,new)
        if (removed or added)and max(len(removed),len(added))<=24:
            signs=shift(group(start),group(removed),group(added),group(end))
            for ix,label in enumerate(signs):
                if ix!=1:frequency[label]+=1
            pairs+=1
        context=group(new)
        symbols+=len(new)
        for width in (2,3,4,5):
            environment.update(" ".join(context[i:i+width])for i in range(len(context)-width+1))
    catalog=schema.derive(samples)
    return dict(pairs=pairs,symbols=symbols,rulebook=catalog,
                frequency=dict(frequency),environment={n:v for n,v in environment.items()if v>=2})


@lru_cache(maxsize=16000)
def fragments(earlier,later):
    left=tuple(schema.TOKEN.findall(earlier))
    right=tuple(schema.TOKEN.findall(later))
    a,b,c,d=delta(left,right)
    return group(a),group(b),group(c),group(d)


def norm(vals):
    low=np.median(vals)
    scale=max(.5,float(np.percentile(abs(vals-low),75)))
    return np.clip((vals-low)/scale,-5,5)


class Experience:
    """One intervention repertoire with a portable role encoder and a calibration prior."""
    def __init__(self,data):
        self.book=schema.Portfolio(data["rulebook"])
        self.frequency=data["frequency"]
        self.environment=data["environment"]

    def add(self,program):
        baseline=len(program.actions)
        tags=self.book.apply(program)
        return baseline,tags

    def features(self,program,choices,base,original,marks):
        # The unconstrained names and specific literals in a project never leave the adapter.
        distribution=self.frequency
        source=self.environment
        predecessor=norm(original.logits)
        x=base.copy()
        local={}
        counts=Counter(a.line for a in choices)
        spans=Counter((a.start,a.end)for a in choices)
        groups=Counter(a.rule for a in choices)
        for i,a in enumerate(choices):
            start,end=a.start,a.end
            if (start,end)not in local:
                left=program.raw[max(0,start-96):start].decode("utf8","ignore").split("\n")[-1]
                right=program.raw[end:end+96].decode("utf8","ignore").split("\n")[0]
                local[start,end]=group(schema.TOKEN.findall(left)[-3:]),group(schema.TOKEN.findall(right)[:3])
            prefix,suffix=local[start,end]
            p,b,c,q=fragments(a.old,a.new)
            prior=prefix+p
            after=q+suffix
            forms=shift(prior,b,c,after)
            smoothed=[math.log1p(distribution.get(s,0)) for s in forms]
            natural_before=[math.log1p(source.get(s,0))for s in neighborhood(prior,b,after)]
            natural_after=[math.log1p(source.get(s,0))for s in neighborhood(prior,c,after)]
            delta_context=[v-u for u,v in zip(natural_before,natural_after)]
            related=[self.book.rules[v]for v in marks.get(a.identity,())]
            length=len(choices)
            name_changes=len(p)+len(q)
            n_groups={type(node).__name__ for node in (a.node,program.parent.get(a.node))}
            more=[*smoothed,*natural_before,*natural_after,*delta_context,
                  predecessor[i],float(original.p[i]),len(related),
                  math.log1p(max([0]+[r["support"]for r in related])),
                  float(any(r["general"] for r in related)),float(any(r["drop"] for r in related)),
                  math.log1p(min([100]+[r["cost"]for r in related])),
                  len(b),len(c),len(c)-len(b),min(name_changes,10),b==c,
                  b.count("$"),c.count("$"),b.count("#"),c.count("#"),
                  not b,not c,len(set(c)-set(b)),a.rule=="operator",
                  math.log1p(spans[start,end]),math.log1p(counts[a.line]),math.log1p(groups[a.rule]),
                  math.log1p(length),int(a.new in program.bindings),int(a.old in program.bindings),
                  ("Compare" in n_groups),("Call" in n_groups),("BinOp"in n_groups)]
            require(len(more)==52,"Representation width")
            x[i,63:115]=more
        return x

    def read(self,program,positions,prior,marks):
        base=program.matrix(positions)
        earlier=prior.read("repair",base)
        inputs=self.features(program,positions,base,earlier,marks)
        return inputs,earlier


class Choice:
    def __init__(self,teacher,experience):
        self.teacher=teacher
        self.experience=experience

    def rank(self,program,catalog,baseline,marks):
        raw,early=self.experience.read(program,catalog,baseline,marks)
        revised=self.teacher.read("repair",raw)
        return revised,early
