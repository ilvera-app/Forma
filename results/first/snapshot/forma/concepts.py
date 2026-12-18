"""A small, pure action space for externally checkable concepts.

Values have strict kinds. A transform is identified by its relation to inputs,
not by the names of variables in any source language. Unsupported operations
never return a fabricated value. The search policy lives outside this module.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property
from typing import Any
import math
import operator as op

from .paths import canonical, digest, require

INT, BOOL, TEXT, ITEMS, REAL = "integer","boolean","text","sequence","real"
KINDS = (INT, BOOL, TEXT, ITEMS, REAL)
KINDS_BY_TYPE = {int:INT,bool:BOOL,str:TEXT,list:ITEMS,float:REAL}
LIMIT = 4096


class Outside(ValueError):
    pass


def kind(x):
    try:
        return KINDS_BY_TYPE[type(x)]
    except KeyError:
        raise Outside("Unsupported value type") from None


def value(x):
    t = kind(x)
    if t == REAL and not math.isfinite(x):
        raise Outside("Nonfinite number")
    if t == INT and x.bit_length() > 128:
        raise Outside("Integer budget exceeded")
    if t == TEXT and len(x)>LIMIT:
        raise Outside("Text budget exceeded")
    if t == ITEMS:
        if len(x)>512 or any(type(a) is list or type(a) is str and len(a)>128 for a in x):
            raise Outside("Flat sequence budget exceeded")
        for a in x:
            value(a)
    return x


def same(x,y):
    if type(x) is not type(y):
        return False
    if isinstance(x,list):
        return len(x)==len(y) and all(same(a,b) for a,b in zip(x,y))
    return x==y


def shape(xs):
    if not xs:
        return None
    t = kind(xs[0])
    return t if all(type(a) is type(xs[0]) for a in xs) else None


@dataclass(frozen=True)
class Term:
    name: str
    args: tuple[Term,...] = ()
    atom: object = None

    @cached_property
    def code(self):
        if self.name in {"input","literal"}:
            return [self.name,self.atom]
        return [self.name,*[x.code for x in self.args]]

    @cached_property
    def identity(self):
        return digest(canonical(self.code))

    @cached_property
    def size(self):
        return 1+sum(a.size for a in self.args)

    @cached_property
    def depth(self):
        return 1+max((a.depth for a in self.args),default=0)

    @cached_property
    def uses(self):
        if self.name == "input":
            return frozenset([self.atom])
        return frozenset().union(*(a.uses for a in self.args))

    def parts(self):
        for a in self.args:
            yield from a.parts()
        yield self

    def solve(self, row):
        if self.name == "input":
            return value(row[self.atom])
        if self.name == "literal":
            return self.atom
        if self.name == "choose":
            cond=self.args[0].solve(row)
            if type(cond) is not bool:
                raise Outside("Expected a Boolean condition")
            return self.args[1 if cond else 2].solve(row)
        return apply(self.name, tuple(a.solve(row) for a in self.args))

    def substitute(self, slots):
        if self.name == "input":
            return slots[self.atom]
        return Term(self.name,tuple(a.substitute(slots) for a in self.args),self.atom)

    @classmethod
    def read(cls, tree, depth=0):
        require(isinstance(tree,list) and 2<=len(tree)<=4 and depth<24,"Invalid relation")
        label=tree[0]
        if label == "input":
            require(type(tree[1]) is int and 0<=tree[1]<16 and len(tree)==2,"Invalid input")
            return arg(tree[1])
        if label == "literal":
            require(len(tree)==2 and not isinstance(tree[1],list),"Invalid literal")
            return literal(tree[1])
        require(label in OPS and len(tree)==OPS[label].arity+1,"Unsupported relation")
        t = cls(label,tuple(cls.read(a,depth+1) for a in tree[1:]))
        require(t.size<=128,"Relation budget exceeded")
        return t


def arg(i):
    return Term("input",(),i)


def literal(a):
    require(type(a) in {int,float,str,bool},"Primitive literal required")
    return Term("literal",(),value(a))


@dataclass(frozen=True)
class Operation:
    arity: int
    run: object
    inputs: tuple
    returns: str | None = None
    symmetric: bool = False
    aligned: bool = False

    def accepts(self, types):
        return (len(types)==self.arity and
                all(x in allowed for x,allowed in zip(types,self.inputs)) and
                (not self.aligned or len(set(types))==1))

    def output(self, types):
        if self.returns:
            return self.returns
        if self.run in (op.getitem, min, max) and self.arity==1 and types[0]==ITEMS:
            return None
        return types[0]


N = (INT,REAL)
COLLECTION = (ITEMS,TEXT)
ORDER = (INT,REAL,TEXT)
OPS = {}
def register(name, fn, inputs, output=None, symmetric=False, aligned=False):
    OPS[name] = Operation(len(inputs),fn,inputs,output,symmetric,aligned)


register("negate",op.neg,(N,))
register("magnitude",abs,(N,))
register("invert",op.not_,((BOOL,),),BOOL)
register("extent",len,(COLLECTION,),INT)
register("total",sum,((ITEMS,),))
register("least",min,(COLLECTION,))
register("greatest",max,(COLLECTION,))
register("order",sorted,((ITEMS,),),ITEMS)
register("reverse",lambda x:x[::-1],(COLLECTION,))
register("trim",str.strip,((TEXT,),))
register("lower",str.lower,((TEXT,),))
register("upper",str.upper,((TEXT,),))
register("fields",str.split,((TEXT,),),ITEMS)
register("every",all,((ITEMS,),),BOOL)
register("some",any,((ITEMS,),),BOOL)
register("string",str,((INT,BOOL,REAL),),TEXT)
register("combine",op.add,(N,N),symmetric=True,aligned=True)
register("difference",op.sub,(N,N),aligned=True)
register("product",op.mul,(N,N),symmetric=True,aligned=True)
register("quotient",op.floordiv,((INT,),(INT,)),INT)
register("ratio",op.truediv,(N,N),REAL)
register("remainder",op.mod,((INT,),(INT,)),INT)
register("smaller",min,(ORDER,ORDER),symmetric=True,aligned=True)
register("larger",max,(ORDER,ORDER),symmetric=True,aligned=True)
register("equal",op.eq,(KINDS,KINDS),BOOL,True,True)
register("different",op.ne,(KINDS,KINDS),BOOL,True,True)
register("below",op.lt,(ORDER,ORDER),BOOL,aligned=True)
register("above",op.gt,(ORDER,ORDER),BOOL,aligned=True)
register("at_most",op.le,(ORDER,ORDER),BOOL,aligned=True)
register("at_least",op.ge,(ORDER,ORDER),BOOL,aligned=True)
register("both",op.and_,((BOOL,),(BOOL,)),BOOL,True)
register("either",op.or_,((BOOL,),(BOOL,)),BOOL,True)
register("append",op.add,(COLLECTION,COLLECTION),aligned=True)
register("contains",op.contains,(COLLECTION,KINDS),BOOL)
register("count",lambda a,b:a.count(b),(COLLECTION,KINDS),INT)
register("item",op.getitem,(COLLECTION,(INT,)))
register("prefix",lambda a,b:a[:b],(COLLECTION,(INT,)))
register("suffix",lambda a,b:a[b:],(COLLECTION,(INT,)))
register("join",str.join,((TEXT,),(ITEMS,)),TEXT)
register("begins",str.startswith,((TEXT,),(TEXT,)),BOOL)
register("ends",str.endswith,((TEXT,),(TEXT,)),BOOL)
register("choose",lambda a,b,c:b if a else c,((BOOL,),KINDS,KINDS))


def apply(name, values):
    fn=OPS[name]
    if not fn.accepts(tuple(kind(v) for v in values)):
        raise Outside("Inputs outside relation")
    if name=="join" and len(values[0])*max(0,len(values[1])-1)>LIMIT:
        raise Outside("Oversize join")
    try:
        return value(fn.run(*values))
    except (TypeError,ArithmeticError,ValueError,IndexError) as err:
        raise Outside(str(err)) from None


def execute(t, rows):
    """Return all responses or a missing observation. No partial successes."""
    try:
        return tuple(t.solve(row) for row in rows)
    except (Outside,IndexError):
        return None


def local_changes(t, atoms=()):
    """Generic edges of the concept graph, with one relation or input changed."""
    if not t.args:
        for alt in atoms:
            if alt.identity!=t.identity:
                yield alt
        return
    for name,fn in OPS.items():
        if fn.arity==len(t.args) and name!=t.name:
            yield Term(name,t.args)
    if len(t.args)==2 and not OPS[t.name].symmetric:
        yield Term(t.name,t.args[::-1])
    if t.name=="choose":
        yield Term(t.name,(t.args[0],t.args[2],t.args[1]))
    for j,k in enumerate(t.args):
        yield k
        for alt in local_changes(k,atoms):
            yield Term(t.name,(*t.args[:j],alt,*t.args[j+1:]))
