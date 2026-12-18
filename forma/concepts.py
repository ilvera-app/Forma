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
        if self.name=="interface":
            return [self.name,self.atom,*[a.code for a in self.args]]
        if self.name in {"input","literal"}:
            return [self.name,self.atom]
        if self.name=="history":
            return [self.name,self.args[0].code,self.atom]
        if self.name=="from_first"and self.atom is not None:
            return [self.name,*[x.code for x in self.args],self.atom]
        return [self.name,*[x.code for x in self.args]]

    @cached_property
    def identity(self):
        return digest(canonical(self.code))

    @cached_property
    def size(self):
        if self.name=="history":
            from .motion import unpack
            return unpack(self.atom).size+self.args[0].size
        return 1+sum(a.size for a in self.args)

    @cached_property
    def depth(self):
        return 1+max((a.depth for a in self.args),default=0)

    @cached_property
    def uses(self):
        if self.name == "input":
            return frozenset([self.atom])
        if self.name in {"accumulate","from_first"}:
            return self.args[0].uses | ((self.args[1].uses|self.args[2].uses)-{14,15})
        if self.name in {"map_each","keep_each"}:
            return self.args[0].uses | (self.args[1].uses-{14})
        return frozenset().union(*(a.uses for a in self.args))

    def parts(self):
        for a in self.args:
            yield from a.parts()
        yield self

    def solve(self, row):
        if self.name in {"accumulate","from_first"}:
            from .fold import stepwise
            return stepwise(self,row)
        if self.name == "input":
            return value(row[self.atom])
        if self.name == "literal":
            return self.atom
        if self.name=="history":
            from .motion import unpack
            items=self.args[0].solve(row)
            if type(items)is not list:raise Outside("Expected a sequence of integer events")
            return unpack(self.atom).solve(items)
        if self.name in {"map_each","keep_each"}:
            items=self.args[0].solve(row)
            if type(items)not in (list,str) or len(items)>512:
                raise Outside("Collection budget")
            output=[]
            prefix=tuple(row[:14])+(None,)*max(0,14-len(row))
            for item in items:
                v=self.args[1].solve((*prefix,item))
                if self.name=="map_each":
                    if type(v) is list or type(v) is str and len(v)>128:
                        raise Outside("Nested collection")
                    output.append(v)
                elif type(v)is not bool:
                    raise Outside("Expected a predicate")
                elif v:
                    output.append(item)
            return value(output)
        if self.name == "choose":
            cond=self.args[0].solve(row)
            if type(cond) is not bool:
                raise Outside("Expected a Boolean condition")
            return self.args[1 if cond else 2].solve(row)
        if self.name=="interface":
            from .interface import run
            return run(self.atom,tuple(a.solve(row)for a in self.args))
        return apply(self.name, tuple(a.solve(row) for a in self.args))

    def substitute(self, slots):
        if self.name == "input":
            if self.atom in (14,15):
                return self
            return slots[self.atom]
        return Term(self.name,tuple(a.substitute(slots) for a in self.args),self.atom)

    @classmethod
    def read(cls, tree, depth=0):
        require(isinstance(tree,list) and depth<24 and
                (2<=len(tree)<=4 or (len(tree)==5 and (tree[0]=="interface" or tree[0]=="from_first"and type(tree[4])is int))),
                "Invalid relation")
        label=tree[0]
        if label=="interface":
            from .interface import operation
            operation(tree[1],len(tree)-2)
            v=cls(label,tuple(cls.read(q,depth+1)for q in tree[2:]),tree[1])
            require(v.size<=128,"Relation budget exceeded")
            return v
        if label == "input":
            require(type(tree[1]) is int and 0<=tree[1]<16 and len(tree)==2,"Invalid input")
            return arg(tree[1])
        if label == "literal":
            require(len(tree)==2 and not isinstance(tree[1],list),"Invalid literal")
            return literal(tree[1])
        if label in ("accumulate","from_first"):
            from .fold import structure
            return structure(cls(label,tuple(cls.read(q,depth+1)for q in tree[1:4]),tree[4]if len(tree)>4 else None))
        if label=="history":
            from .motion import unpack
            require(len(tree)==3 and type(tree[2])is str,"Missing trajectory")
            m=unpack(tree[2])
            t=cls(label,(cls.read(tree[1],depth+1),),m.tag)
            require(t.size<=128,"Large hidden state")
            return t
        require((label in OPS and len(tree)==OPS[label].arity+1) or
                (label in EXTENDED and len(tree)==EXTENDED[label][0]+1),"Unsupported relation")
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


def bounded_power(a,b):
    if type(a)not in (int,float)or type(b)is not int or abs(b)>16:
        raise Outside("Power limit")
    return a**b


def indexes(n):
    if type(n)is not int or abs(n)>512:
        raise Outside("Index bounds")
    return list(range(n))


def distinct(x):
    if type(x)not in (list,str):
        raise Outside("Expected a collection")
    return list(dict.fromkeys(x))


EXTENDED={"map_each":(2,None),"keep_each":(2,None),"power":(2,bounded_power),
          "indexes":(1,indexes),"unique":(1,distinct),"integer":(1,int),
          "xor":(2,op.xor),"intersect_bits":(2,op.and_),"union_bits":(2,op.or_)}


def apply(name, values):
    if name in EXTENDED:
        try:
            return value(EXTENDED[name][1](*values))
        except (ValueError,TypeError,ArithmeticError) as err:
            raise Outside(str(err)) from None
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


def integral(t):
    """Terms whose successful evaluations always return a strict integer."""
    if t.name=="literal":return type(t.atom)is int
    if t.name in {"history","accumulate","from_first","extent","count","integer","quotient","remainder"}:return True
    if t.name in {"negate","magnitude","combine","difference","product","larger","smaller"}:
        return all(integral(v)for v in t.args)
    if t.name=="choose":return all(integral(v) for v in t.args[1:])
    return False


def neutral(t):
    """Remove only identities that retain type and evaluation of the open operand."""
    if len(t.args)!=2:return t
    a,b=t.args
    unit={"combine":0,"difference":0,"quotient":1,"product":1,"power":1}
    if t.name not in unit:return t
    v=unit[t.name]
    if b.name=="literal" and same(v,b.atom)and integral(a):return a
    if t.name in {"combine","product"} and a.name=="literal" and same(v,a.atom)and integral(b):return b
    return t


def simplify(t):
    """Reduce only closed, pure subexpressions. Retain evaluation of open guards and errors."""
    if not t.args:
        return t
    children=tuple(simplify(a)for a in t.args)
    if t.name=="choose"and children[0].name=="literal"and type(children[0].atom)is bool:
        return children[1 if children[0].atom else 2]
    changed=any(left is not right for left,right in zip(children,t.args,strict=True))
    result=Term(t.name,children,t.atom)if changed else t
    if not result.uses:
        answer=execute(result,[()])
        if answer and type(answer[0])is not list:
            return literal(answer[0])
    return neutral(result)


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
    if len(t.args)==2 and t.name in OPS and not OPS[t.name].symmetric:
        yield Term(t.name,t.args[::-1])
    if t.name=="choose":
        yield Term(t.name,(t.args[0],t.args[2],t.args[1]))
    for j,k in enumerate(t.args):
        yield k
        for alt in local_changes(k,atoms):
            yield Term(t.name,(*t.args[:j],alt,*t.args[j+1:]),t.atom)
