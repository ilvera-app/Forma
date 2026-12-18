"""Higher-order relationships and their grounding in earlier observed programs.

The interpreter already supplies the exact semantics. This module suggests
possible compositions and scores their compatibility with a stated problem.
The training corpus supplies correlations, not task-specific decoding rules.
"""
from __future__ import annotations

import ast
from collections import Counter
import itertools
from functools import cached_property, lru_cache
import math
import re
import numpy as np

from .concepts import (Term,OPS,EXTENDED,INT,BOOL,REAL,TEXT,ITEMS,value,kind,shape,execute,same,arg,literal,Outside)
from .imagine import Situation,Point,Search,summary,generalization
from .requirements import OPERATIONS,syntax
from .python_edge import CALL,METHOD,INFIX
from .paths import MODELS,key,require,sha,read,canonical
from .mind import normalized,pack,features

CODES=tuple([*OPS,*EXTENDED])
NUM={INT,REAL}
COLL={ITEMS,TEXT}
ACTIONS={**{k:k for k in CODES},**INFIX,**CALL,**METHOD,
         "map_each":"map","keep_each":"filter","indexes":"range","unique":"set","integer":"int",
         "negate":"-","invert":"not","contains":"in","choose":"if"}
ACTIONS["reverse"]="reversed"
LOOKUP=tuple(sorted(set(ACTIONS.values())))
SLOT={n:LOOKUP.index(ACTIONS[n]) for n in CODES}


def of_source(code):
    """Measurement of a source program. No parser inference is passed off as an action."""
    tree=ast.parse(code)
    observed=Counter()
    for node in ast.walk(tree):
        if type(node)in OPERATIONS:
            observed[OPERATIONS[type(node)]]+=1
        if isinstance(node,ast.Call):
            observed[getattr(node.func,"id",getattr(node.func,"attr",""))]+=1
        if isinstance(node,ast.Subscript):
            observed["item"]+=1
            if isinstance(node.slice,ast.Slice):
                observed["prefix" if node.slice.upper else "suffix"]+=1
                if node.slice.step:observed["reversed"]+=1
        if isinstance(node,(ast.If,ast.IfExp)):
            observed["if"]+=1
        if isinstance(node,(ast.For,ast.comprehension)):
            observed["map"]+=1
        if isinstance(node,ast.comprehension)and node.ifs:
            observed["filter"]+=1
    return np.array([int(observed[t]>0)for t in LOOKUP],dtype="f")


def vector(t):
    x=np.zeros(len(LOOKUP),dtype="f")
    for child in t.parts():
        if child.name in SLOT:
            x[SLOT[child.name]]+=1
    return x


def histogram(request,width=1536):
    import hashlib
    tokens=re.findall("[a-z]+|[0-9]+|[^a-z0-9_ ]",request.lower())
    words=[t for t in tokens if len(t)>1]
    units=words+[" ".join(pair)for pair in zip(words,words[1:])]
    features=np.zeros(width,"f")
    for x in units:
        b=hashlib.blake2b(x.encode(),digest_size=4).digest()
        features[int.from_bytes(b,"little")%width]+=(-1 if b[-1]>=128 else 1)
    return normalized(features)


def train_grounding(words,counts,labels):
    def fit_parts(x):
        mean=x.mean(0)
        return mean,normalized(x-mean)
    mu,x=fit_parts(words)
    mv,z=fit_parts(counts)
    mu_y=labels.mean(0)
    kernel=.58*x@x.T+.42*z@z.T
    weights=np.linalg.solve(kernel+.52*np.eye(len(labels)),labels-mu_y)
    return dict(words=x,lexical=z,basis=weights.astype("f"),mean=mu,center=mv,base=mu_y,
                actions=np.array(LOOKUP))


class Grounding:
    def __init__(self,path=None,params=None):
        if params is not None:
            self.data=params
            self.identity=key([v.shape for v in params.values()])
        else:
            p=path or MODELS/"effect-words.npz"
            with np.load(p,allow_pickle=False)as data:
                self.data={k:data[k]for k in data.files}
            self.identity=sha(p)
        require(tuple(self.data["actions"])==LOOKUP,"Changed interface")

    def read(self,brief,verbal):
        d=self.data
        if verbal is None:
            return np.zeros_like(d["base"])
        x=normalized(np.asarray(verbal)-d["mean"])
        z=normalized(histogram(brief)-d["center"])
        similarities=.58*(d["words"]@x)+.42*(d["lexical"]@z)
        predicted=similarities@d["basis"]
        return np.clip(predicted/np.sqrt(np.maximum(.025,d["base"])),-2.5,2.5)


def evidence_fit(t,opinion):
    visits=vector(t)
    return float((visits@opinion)/max(1.,np.sqrt(float(visits.sum()))))


def a(name,*terms):
    return Term(name,tuple(terms))


def elementary(sit):
    """Produce typed root and lifted subtrees. No observed answers used as numeric constants."""
    for i,c in enumerate(sit.columns):
        k=shape(c)
        if k:
            yield arg(i),k


def numeric(args):
    # Small primitives from the calculus. Variables remain symbols.
    ys=[(x,t)for x,t in args if t in NUM]
    for x,t in ys:
        for i in [2,3,4]:
            yield a("power",x,literal(i)),t
        if t==INT:
            yield a("indexes",x),ITEMS
            yield a("indexes",a("magnitude",x)),ITEMS
            yield a("indexes",a("combine",x,literal(1))),ITEMS
        if t==REAL:
            yield a("integer",x),INT
    for (x,t),(y,k)in itertools.permutations(ys,2):
        if k==INT:
            yield a("power",x,y),t
        if t==k==INT:
            for name in ("xor","intersect_bits","union_bits"):
                yield a(name,x,y),INT
        for n in ("difference","ratio","product","combine"):
            yield a(n,x,y),REAL if n=="ratio" else t


def lifted(collection,element,args):
    """Derive functions on each participant and use a derived predicate to retain participants."""
    x=arg(14)
    simple=[(a("unique",collection),ITEMS),(a("reverse",collection),ITEMS)]
    for p,k in simple:
        yield p,k
    functions=[]
    if element in NUM:
        functions+=[(a(n,x),element)for n in ("magnitude","negate")]
        functions+=[(a("power",x,literal(j)),element)for j in (2,3)]
        functions+=[(t,k)for t,k in args if k in NUM]
        if element==INT:
            functions.extend([(a("remainder",x,literal(2)),INT),(a("string",x),TEXT)])
    if element==TEXT:
        functions.extend([(a(n,x),TEXT)for n in ("upper","lower","trim","reverse")])
        functions.extend([(a("extent",x),INT),(a("integer",x),INT)])
    operands=[*args,(literal(0),INT),(literal(1),INT),(literal(2),INT),(literal(""),TEXT)]
    for other,k in operands:
        if k!=element or k not in NUM|{TEXT}:
            continue
        if other.uses and k in NUM:
            for n in ("combine","difference","product"):
                functions.append((a(n,x,other),element))
        for op in ("below","above","equal","different","at_least","at_most"):
            test=a(op,x,other)
            yield a("keep_each",collection,test),ITEMS
            yield a("map_each",collection,test),ITEMS
    if element==INT:
        for op in ("equal","different"):
            predicate=a(op,a("remainder",x,literal(2)),literal(0))
            yield a("keep_each",collection,predicate),ITEMS
            yield a("map_each",collection,predicate),ITEMS
    for body,kind0 in functions:
        yield a("map_each",collection,body),ITEMS


def complete(seq,kind0,wanted):
    if kind0==wanted:
        yield seq
    if kind0 not in COLL:
        if kind0 in NUM and wanted==INT:
            yield a("integer",seq)
        if kind0 in NUM and wanted in NUM:
            for n in ("magnitude","negate"):
                yield a(n,seq)
        return
    if wanted==ITEMS:
        yield a("order",seq)
        yield a("reverse",seq)
    if wanted in NUM|{TEXT}:
        for op in ("total","extent","least","greatest"):
            yield a(op,seq)
    if wanted==TEXT:
        for t in (""," "):
            yield a("join",literal(t),seq)
    if wanted==BOOL:
        yield a("every",seq)
        yield a("some",seq)


def possibilities(sit):
    args=list(elementary(sit))
    wanted=sit.output_kind
    for p,k in numeric(args):
        yield from complete(p,k,wanted)
        for t,v in args:
            if k in NUM and v==k and wanted in NUM:
                for n in ("product","combine","difference","ratio"):
                    yield a(n,p,t)
                    if n=="difference":
                        yield a(n,t,p)
        if k==ITEMS:
            for candidate,typ in lifted(p,INT,args):
                if candidate.name=="map_each"and not candidate.args[1].uses.intersection({14}):
                    yield from complete(candidate,typ,wanted)
    for t,k in args:
        if k==TEXT:
            yield a("integer",t)
            yield from complete(a("unique",t),ITEMS,wanted)
        if k not in COLL:
            continue
        values=[y for row in sit.columns[t.atom]for y in row]
        element=shape(values)if values else None
        for candidate,typ in lifted(t,element,args):
            yield from complete(candidate,typ,wanted)
        for op in ("total","extent","least","greatest"):
            p=a(op,t)
            if wanted in NUM:
                for q in ("total","extent","least","greatest"):
                    if op!=q:
                        for name in ("combine","difference","ratio","product"):
                            yield a(name,p,a(q,t))
            if wanted==BOOL:
                for other,t0 in args:
                    if t0 in NUM:
                        for label in ("equal","below","above"):
                            yield a(label,p,other)


def elaborate(sit,grounded,limit,seen=()):
    """Pay for every attempted execution, including a failed type check or overflow."""
    known=set(seen)
    queue=[]
    for i,t in enumerate(possibilities(sit)):
        if t.size>22 or not t.uses or t.identity in known:
            continue
        known.add(t.identity)
        fit=evidence_fit(t,grounded)
        ranking=fit*.45-.23*math.log2(1+t.size)+.11*len(t.uses)
        queue.append((ranking,i,t))
    queue.sort(key=lambda t:(-t[0],t[1]))
    examined=0
    exact=[]
    for score,i,t in queue[:limit]:
        result=sit.observe(t)
        examined+=1
        if result and result.matches:
            result.probability=float(1./(1+math.exp(-max(-10,min(10,score)))))
            result.route="lifted composition"
            exact.append(result)
    return exact,examined,len(queue)
