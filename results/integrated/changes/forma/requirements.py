"""Separate a desired outcome from a constraint on the implementation itself.

A learned reader proposes signed bindings. The symbol vocabulary belongs
to the Python interface. The satisfaction test observes the actual emitted
syntax. A reference to a symbol is never by itself an instruction to use it.
"""
from __future__ import annotations

import ast
from collections import Counter
import re
from functools import lru_cache

import numpy as np

from .paths import MODELS,key,sha,read,require
from .python_edge import METHOD,CALL,INFIX
from .transfer import language

OPERATIONS={ast.Add:"+",ast.Sub:"-",ast.Mult:"*",ast.MatMult:"@",ast.Div:"/",ast.Mod:"%",
            ast.Pow:"**",ast.FloorDiv:"//",ast.LShift:"<<",ast.RShift:">>",ast.BitOr:"|",
            ast.BitXor:"^",ast.BitAnd:"&",ast.Invert:"~",ast.Not:"not",ast.USub:"-",
            ast.UAdd:"+",ast.Eq:"==",ast.NotEq:"!=",ast.Lt:"<",ast.LtE:"<=",ast.Gt:">",
            ast.GtE:">=",ast.And:"and",ast.Or:"or",ast.In:"in"}
NAMES=set([*METHOD.values(),*CALL.values(),"range","set","list","dict","int","float","bin","pow","round",
           "filter","map","reduce","zip","enumerate","reversed","sort","while","for","lambda",
           "comprehension","recursion"])
SIGNS={op for op in OPERATIONS.values() if not op.isalpha()}
INDEX=sorted(NAMES|SIGNS)
MARK=re.compile(r"\*\*|//|>=|<=|<<|>>|==|!=|[^\W\d]\w*|\d+|[^\s]")
LABELS=("mention","include","avoid")


def syntax(source):
    tree=ast.parse(source)
    found=Counter()
    for node in ast.walk(tree):
        k=type(node)
        if k in OPERATIONS:
            found[OPERATIONS[k]]+=1
        if isinstance(node,ast.Call):
            target=node.func
            if isinstance(target,ast.Name):
                found[target.id]+=1
            if isinstance(target,ast.Attribute):
                found[target.attr]+=1
        if isinstance(node,ast.comprehension):
            found["comprehension"]+=1
            found["for"]+=1
        if isinstance(node,ast.For):
            found["for"]+=1
        if isinstance(node,ast.While):
            found["while"]+=1
        if isinstance(node,ast.Lambda):
            found["lambda"]+=1
        if isinstance(node,ast.FunctionDef):
            found["recursion"]+=sum(isinstance(s,ast.Call)and isinstance(s.func,ast.Name)
                                     and s.func.id==node.name for s in ast.walk(node))
    return {k:v for k,v in found.items()if k in INDEX and v}


def locations(text):
    tokens=[]
    anchors=[]
    for match in MARK.finditer(text):
        t=match[0].casefold()
        if t in INDEX:
            anchors.append((len(tokens),t,match.start(),match.end()))
            tokens.append("operation")
        else:
            tokens.append(t)
    return tokens,anchors


def read_context(tokens,indices,reader=None):
    if not indices:
        return np.zeros((0,384*6),dtype="f")
    sensor=reader or language()
    x=sensor.encode(tokens)
    out=[]
    for i in indices:
        def avg(start,end):
            window=x[max(0,start):min(len(x),end)]
            return window.mean(0) if len(window)else np.zeros(x.shape[1],"f")
        out.append(np.hstack([x[i],avg(i-2,i),avg(i-6,i-2),avg(i+1,i+4),
                        avg(i-1,i+2),avg(0,len(x))]))
    return np.stack(out).astype("f")


@lru_cache(maxsize=1)
def weights():
    path=MODELS/"binding.npz"
    require(sha(path)==read(path.with_suffix(".json"))["weight"],"Changed role reader")
    with np.load(path,allow_pickle=False)as data:
        return {name:data[name]for name in data.files}


def predict(x,w):
    z=(x-w["mean"])*w["inverse"]
    y=z@w["directions"]+w["bias"]
    p=np.exp(y-y.max(1,keepdims=True))
    return p/p.sum(1,keepdims=True)


def read_limits(text,reader=None):
    """Propose implementation bindings. Keep the span, all competing readings and abstentions."""
    require(isinstance(text,str)and len(text)<65536,"Missing brief")
    out=[]
    index=0
    for line in text.splitlines(keepends=True):
        tokens,slots=locations(line)
        if not slots or line.strip().startswith(("assert ",">>>")) or not tokens:
            index+=len(line)
            continue
        if len(tokens)>180 or len(out)+len(slots)>60:
            out.append(dict(symbol=None,status="length",active=False))
            break
        try:
            x=read_context(tokens,[s[0]for s in slots],reader)
        except ValueError:
            out.append(dict(symbol=None,status="unavailable",active=False))
            break
        p=predict(x,weights())
        for j,(k,symbol,a,b) in enumerate(slots):
            choice=int(p[j].argmax())
            out.append(dict(symbol=symbol,proposed=LABELS[choice],confidence=float(p[j,choice]),
                        alternatives=dict(zip(LABELS,map(float,p[j]))),span=[index+a,index+b],
                        active=bool(choice and p[j,choice]>=.80),source="inferred",confirmed=False))
        index+=len(line)
    return out


def obligations(readings,include=(),avoid=()):
    require(set(include)|set(avoid)<=(set(INDEX)),"Unknown implementation symbol")
    result=[]
    for terms,positive in [(include,True),(avoid,False)]:
        for t in terms:
            result.append(dict(symbol=t,required=positive,source="explicit",confirmed=True))
    for item in readings:
        if item.get("active") and item["proposed"]=="avoid":
            # A potentially forbidden operation can hold a suggestion for review.
            # A guessed positive preference has no corresponding power to force one.
            result.append(dict(symbol=item["symbol"],required=False,source="inferred",confirmed=False))
    return result


def examine(program,requirements,readings=()):
    """Bounded claim. No dynamic reflection or equivalence of algorithms is inferred."""
    found=syntax(program)
    hard=[dict(**c,observed=found.get(c["symbol"],0),
               met=(c["symbol"]in found)==c["required"])for c in requirements]
    preferred=[r["symbol"]for r in readings if r.get("active")and r.get("proposed")=="include"]
    fit=sum(t in found for t in preferred)/len(preferred) if preferred else None
    return dict(observed=found,constraints=hard,permitted=all(v["met"]for v in hard),
                preference=fit,claim="operator tokens and syntactic calls only")
