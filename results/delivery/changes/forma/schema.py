"""Learn portable changes to an expression, keeping participant identities.

Project spellings stay at the boundary. An old and a new expression share
captures. A change can be applied only when its input structure matches and
every referenced participant has a known binding. A successful match says
nothing about intent or correctness. The isolated checker still decides.
"""
from __future__ import annotations

import ast
from collections import Counter,defaultdict
import copy
from dataclasses import dataclass
from functools import cached_property,lru_cache
import keyword
import math
import operator
import re
import warnings

from . import amend
from .paths import key,require,sha,read,MODELS
from .project import parse_python

# Limit introductions to a closed, ordinary expression vocabulary.
ALLOWED=set("min max len sorted sum abs list tuple set str int float bool any all zip range enumerate pow divmod "
            "round reversed map filter ord chr bin hex count index join lower upper split strip replace reverse "
            "append pop add sort copy get items keys values bit_count find startswith endswith gcd sqrt ceil floor".split())
SCALARS={None,True,False,-1,0,1,2,3,4,5,8,10,16,32,64,""," ","\n",",","0","1"}
IGNORE=(ast.expr_context,ast.operator,ast.unaryop,ast.cmpop,ast.boolop)
BAD=(ast.Yield,ast.YieldFrom,ast.Await,ast.NamedExpr,ast.Lambda,ast.FormattedValue,ast.JoinedStr)
WIDTH=36


def expression(node):
    return isinstance(node,ast.expr) and isinstance(getattr(node,"ctx",ast.Load()),ast.Load) and \
           not isinstance(node,(ast.Starred,ast.Slice,*BAD))


def fingerprint(node):
    return ast.dump(node,annotate_fields=False,include_attributes=False)


def boundary(before,after):
    """Descend through equal context until the parent of the changed role is found."""
    def difference(left,right):
        if type(left)!=type(right):
            return [(left,right)]
        if isinstance(left,ast.AST):
            return [] if fingerprint(left)==fingerprint(right)else [(left,right)]
        if type(left)is list:
            if len(left)!=len(right):return [(left,right)]
            return [d for l,r in zip(left,right)for d in difference(l,r)]
        return []if left==right else [(left,right)]
    a,b=before,after
    paths=[]
    while True:
        if expression(a)and expression(b):
            paths.append((a,b))
        if not isinstance(a,ast.AST)or type(a)!=type(b):
            break
        ds=[]
        for k,v in ast.iter_fields(a):
            ds.extend(difference(v,getattr(b,k)))
            if len(ds)>1:break
        if len(ds)!=1 or not isinstance(ds[0][0],ast.AST):break
        a,b=ds[0]
    return paths


def induce(left,right):
    """Anti-unify common participants. No task-specific response constant may become a rule."""
    nodes=[*ast.walk(left),*ast.walk(right)]
    if len(nodes)>180 or any(isinstance(v,BAD) for v in nodes):return None
    targets={fingerprint(n)for n in ast.walk(right)if expression(n)}
    numbered={}
    old_names=set()
    count=0
    def read_node(n,second=False,root=False):
        nonlocal count
        count+=1
        require(count<=WIDTH*2,"Schema too large")
        if isinstance(n,list):
            return ["seq",*[read_node(x,second)for x in n]]
        if not isinstance(n,ast.AST):
            require(type(n) in (str,int,float,bool,type(None)) and
                    (type(n)is not str or n in ALLOWED or n in SCALARS),"Project spelling")
            return ["value",n]
        require(not isinstance(n,ast.Constant)or (n.value in SCALARS and type(n.value)in
                (int,str,bool,type(None))),"Unbound new literal")
        if expression(n):
            identity=fingerprint(n)
            if second and identity in numbered:
                return ["slot",numbered[identity]]
            if not second and (identity in targets and not isinstance(n,ast.Constant)
                               or isinstance(n,ast.Name) and n.id not in ALLOWED):
                tag=numbered.setdefault(identity,len(numbered))
                old_names.add(identity)
                return ["slot",tag]
            if isinstance(n,ast.Name) and n.id not in ALLOWED:
                raise ValueError("Unbound new role")
        if isinstance(n,ast.Attribute):
            require(n.attr in ALLOWED,"Unportable member")
        return [type(n).__name__,*[read_node(v,second)for _,v in ast.iter_fields(n)]]
    try:
        x=read_node(left,root=True)
        y=read_node(right,True,True)
        require(key(x)!=key(y)and len(numbered)<=5,"Missing change")
        if x[0]=="slot"and not numbered:return None
        return [x,y]
    except (ValueError,TypeError,OverflowError,RecursionError):
        return None


def learn(before,after):
    a,b=parse_python(before),parse_python(after)
    if a is None or b is None:return []
    found={}
    for l,r in boundary(a,b)[-3:]:
        pair=induce(l,r)
        if pair:
            found[key(pair)]=pair
    return list(found.values())


def match(tree,value,bindings):
    tag=tree[0]
    if tag=="slot":
        if not expression(value):return False
        j=tree[1]
        if j in bindings:return fingerprint(value)==fingerprint(bindings[j])
        bindings[j]=value
        return True
    if tag=="value":return type(tree[1])is type(value) and tree[1]==value
    if tag=="seq":
        return isinstance(value,list)and len(value)==len(tree)-1 and all(
            match(x,v,bindings)for x,v in zip(tree[1:],value))
    return type(value).__name__==tag and all(match(sub,getattr(value,k,None),bindings)
                                     for k,sub in zip(value._fields,tree[1:],strict=True))


def build(tree,bindings):
    tag=tree[0]
    if tag=="slot":
        return bindings[tree[1]]
    if tag=="value":return tree[1]
    if tag=="seq":return [build(t,bindings)for t in tree[1:]]
    cls=getattr(ast,tag,None)
    require(isinstance(cls,type)and issubclass(cls,ast.AST),"Unrecognized tree form")
    return cls(*[build(c,bindings)for c in tree[1:]])


def pieces(tree):
    yield tree
    if tree[0]not in ("slot","value"):
        for t in tree[1:]:
            yield from pieces(t)


def features_of_rule(pair):
    old,new=pair
    a,b=list(pieces(old)),list(pieces(new))
    return dict(cost=len(a)+len(b),general=old[0]=="slot",drop=new[0]=="slot",
                retention=len({t[1] for t in b if t[0]=="slot"}),
                requires=sorted(set(t[1]for t in b if t[0]=="value"and type(t[1])is str and t[1]in ALLOWED)))


class Portfolio:
    def __init__(self,choices):
        self.by_class=defaultdict(list)
        self.rules=choices
        for i,k in enumerate(choices):
            start=k["pair"][0][0]
            self.by_class[start].append((i,k))

    def apply(self,program,limit=1100):
        indices={}
        total=0
        count=len(program.actions)
        bank={}
        signatures={}
        range_of=defaultdict(list)
        for a in program.actions:
            range_of[a.start,a.end].append(a)
        for n in program.nodes:
            if not expression(n)or program.field.get(n)in ("func","targets","target"):continue
            if isinstance(n,ast.Name)and n.id not in program.bindings:continue
            classes=[type(n).__name__]
            if isinstance(n,(ast.Name,ast.BinOp,ast.UnaryOp,ast.Call,ast.Subscript,ast.Compare,ast.Attribute)):
                classes.append("slot")
            place=program.start(n),program.stop(n)
            if place[1]-place[0]>196:continue
            raw=program.text(n)
            if "\n"in raw or "#"in raw:continue
            cache=None
            for tag in classes:
                for j,rule in self.by_class.get(tag,()):
                    if set(rule["requires"])&program.bindings.keys():continue
                    older,newer=rule["pair"]
                    bindings={}
                    if not match(older,n,bindings):continue
                    try:
                        new=build(newer,bindings)
                        if not expression(new)or type(new) is ast.Name and new.id in program.bindings and program.bindings[new.id]>n.lineno:
                            continue
                        value=ast.unparse(new)
                    except (ValueError,TypeError,RecursionError,AttributeError):continue
                    if not value or value==raw or len(value)>196 or "\n"in value:continue
                    tiny=isinstance(new,(ast.Name,ast.Constant,ast.Call,ast.Attribute,ast.Subscript))
                    text=value if tiny else "("+value+")"
                    if template_key(raw)==template_key(text):continue
                    if cache is None:
                        cache={template_key(e.new):e for e in range_of[place]}
                    sign=template_key(text)
                    cost=max(.25,1.05-.12*math.log1p(rule["support"])+.015*rule["cost"])
                    if sign in cache:
                        action=cache[sign]
                    else:
                        length=len(program.actions)
                        program.add(n,text,"sibling",cost)
                        if len(program.actions)==length:continue
                        action=program.actions[-1]
                        cache[sign]=action
                    indices.setdefault(action.identity,[]).append(j)
                    total+=1
                    if len(program.actions)-count>=limit:
                        return indices
        return indices


def template_key(s):
    """Collapse only spelling variants of a replacement in the same expression slot."""
    v=normalize_fragment(s)
    return (len(v),v)


TOKEN=re.compile(r"""(?:\*\*=?|//=?|<<=?|>>=?|!=|==|<=|>=|[-+*/%&|^]=)|(?:'(?:\\.|[^'\\])*'|"(?:\\.|[^"\\])*")|(?:\w+)|[^\s]""")


@lru_cache(maxsize=16384)
def normalize_fragment(s):
    bits=TOKEN.findall(s)
    if len(bits)>2 and bits[0]=="("and bits[-1]==")":
        level=0
        for i,t in enumerate(bits):
            level+=(t=="(")-(t==")")
            if level==0:break
        if i==len(bits)-1:bits=bits[1:-1]
    return tuple(bits)


def derive(samples):
    rules={}
    source=defaultdict(set)
    for problem,a,b in samples:
        if not(a and b):continue
        for pair in learn(a,b):
            sign=key(pair)
            rules[sign]=pair
            source[sign].add(problem)
    reservoir=[]
    for sign,pair in rules.items():
        stats=features_of_rule(pair)
        # Repeated shape across problems, or a more constrained multi-node pattern.
        support=len(source[sign])
        if support<(4 if stats["general"]else 2):continue
        if stats["general"]and not stats["retention"]:continue
        reservoir.append(dict(id=sign,pair=pair,support=support,**stats))
    return sorted(reservoir,key=lambda r:(-r["support"],r["cost"],r["id"]))
