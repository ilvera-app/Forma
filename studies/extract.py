"""Extract anonymous expression shapes from earlier code. The AST stays inert."""
from __future__ import annotations

import ast
from collections import Counter,defaultdict
from dataclasses import dataclass
import textwrap,sys,warnings

from forma.concepts import Term,OPS,EXTENDED,arg,literal,Outside
from forma.interface import API
from forma.python_edge import CALL,METHOD,OPERATOR
from forma.paths import HOME,STATE,MODELS,read,key,sha,seal,require,canonical
from studies.archive import cases
from studies.outcomes import curriculum

BASE=STATE/"combinations"
RESULT=HOME/"results/combinations"
STUDY=HOME/"studies/ABSTRACTION.md"


def sources():
    for item in curriculum("fit"):
        yield ("functions",item["subject"]),item["code"]
    seen=set()
    for r,text in cases("fit"):
        # All versions of the same file count as one group. Take the relevant
        # slice of the earlier code, not the subsequent revision or diff.
        lines=text.splitlines()
        source=textwrap.dedent("\n".join(lines[r["start"]-1:r["end"]]))
        group=("project",r["project"],r["file"])
        identifier=key([group,source])
        if identifier in seen:continue
        seen.add(identifier)
        yield group,source
    for t in read(STATE/"natural/fit.json"):
        if t.get("source"):yield ("program",t["cluster"]),t["source"]


CALLS={(fn,OPS[n].arity):(n,None)for n,fn in CALL.items()}
METHODS={(fn,OPS[n].arity):(n,None)for n,fn in METHOD.items()}
CALLS.update({("int",1):("integer",None),("pow",2):("power",None),
              ("range",1):("indexes",None),("range",2):("interface","span"),
              ("range",3):("interface","by")})
for n,p in API.items():
    if p.style=="call":CALLS[p.syntax,len(p.inputs)]="interface",n
    if p.style=="method":METHODS[p.syntax,len(p.inputs)]="interface",n


def surface(x):
    """Recognize the top action. Alternative meanings of operator syntax are guesses."""
    if isinstance(x,ast.UnaryOp):
        if isinstance(x.op,ast.USub):yield "negate",None,(x.operand,)
        if isinstance(x.op,ast.Not):yield "invert",None,(x.operand,)
        if isinstance(x.op,ast.Invert):yield "interface","complement",(x.operand,)
    if isinstance(x,ast.BinOp):
        op=type(x.op)
        z=x.left,x.right
        if op in OPERATOR:yield OPERATOR[op],None,z
        if op==ast.Add:yield "append",None,z
        if op==ast.Mult:yield "interface","repeat",z
        if op==ast.Pow:yield "power",None,z
        if op==ast.LShift:yield "interface","shift_left",z
        if op==ast.RShift:yield "interface","shift_right",z
        if op in (ast.BitAnd,ast.BitOr,ast.BitXor):
            yield {ast.BitAnd:"intersect_bits",ast.BitOr:"union_bits",ast.BitXor:"xor"}[op],None,z
    if isinstance(x,ast.Compare)and len(x.ops)==1:
        op=type(x.ops[0])
        if op in OPERATOR:yield OPERATOR[op],None,(x.left,x.comparators[0])
        if op==ast.In:yield "contains",None,(x.comparators[0],x.left)
    if isinstance(x,ast.IfExp):
        yield "choose",None,(x.test,x.body,x.orelse)
    if isinstance(x,ast.Subscript):
        q=x.slice
        if isinstance(q,ast.Slice):
            a,b,c=q.lower,q.upper,q.step
            if a and b and not c:yield "interface","window",(x.value,a,b)
            elif (a or b)and not c:yield "prefix"if b else "suffix",None,(x.value,b or a)
            elif c and not(a or b):
                if isinstance(c,ast.UnaryOp)and isinstance(c.op,ast.USub)and isinstance(c.operand,ast.Constant)and c.operand.value==1:
                    yield "reverse",None,(x.value,)
                yield "interface","stride",(x.value,c)
        else:yield "item",None,(x.value,q)
    if isinstance(x,ast.Call)and not x.keywords:
        if isinstance(x.func,ast.Name):
            name=x.func.id
            if (name,len(x.args))in CALLS:
                label,tag=CALLS[name,len(x.args)]
                yield label,tag,tuple(x.args)
            if name=="list"and len(x.args)==1 and isinstance(x.args[0],ast.Call)and isinstance(x.args[0].func,ast.Name):
                sub=x.args[0]
                if sub.func.id=="set"and len(sub.args)==1:yield "unique",None,(sub.args[0],)
        if isinstance(x.func,ast.Attribute):
            k=x.func.attr,len(x.args)+1
            if k in METHODS:
                label,tag=METHODS[k]
                yield label,tag,(x.func.value,*x.args)
    if isinstance(x,ast.List)and len(x.elts)in (1,2):
        yield "interface","single"if len(x.elts)==1 else "duo",tuple(x.elts)
    if isinstance(x,(ast.ListComp,ast.GeneratorExp))and len(x.generators)==1:
        g=x.generators[0]
        if isinstance(g.target,ast.Name)and not g.is_async:
            if not g.ifs:yield "map_each",None,(g.iter,x.elt)
            if len(g.ifs)==1 and isinstance(x.elt,ast.Name)and x.elt.id==g.target.id:
                yield "keep_each",None,(g.iter,g.ifs[0])


def small(x):
    v=None
    if isinstance(x,ast.Constant):v=x.value
    if isinstance(x,ast.UnaryOp)and isinstance(x.op,ast.USub)and isinstance(x.operand,ast.Constant)and type(x.operand.value)in (float,int):
        v=-x.operand.value
    if (type(v)is int and abs(v)<=32 or type(v)is bool or type(v)is float and v in (-1.,0.,.5,1.,2.)or
        type(v)is str and len(v)<=1 and v.isascii()):
        return literal(v)


def bind(top,depth,keep):
    slots={}
    def child(x,left,binder=None):
        if binder and isinstance(x,ast.Name)and x.id==binder:return arg(14)
        if keep:
            atom=small(x)
            if atom:return atom
        if left:
            variant=next(surface(x),None)
            if variant:return unpack(x,variant,left,binder)
        if binder and any(isinstance(v,ast.Name)and v.id==binder for v in ast.walk(x)):
            raise Outside("Leaking bound role")
        role=ast.dump(x,include_attributes=False)
        if role not in slots:slots[role]=len(slots)
        if len(slots)>3:raise Outside("Too many roles")
        return arg(slots[role])
    def unpack(x,v,left,binder):
        label,tag,args=v
        if label in ("map_each","keep_each"):
            if binder:raise Outside("Nested binder")
            sequence=child(args[0],left-1)
            body=child(args[1],left-1,x.generators[0].target.id)
            if 14 not in body.uses:raise Outside("No element dependence")
            operands=sequence,body
        else:operands=tuple(child(y,left-1,binder)for y in args)
        return Term(label,operands,tag)
    return unpack(*top,depth,None)


def pieces(text):
    tree=ast.parse(text)
    variants={}
    for x in ast.walk(tree):
        for v in surface(x):
            for depth,keep in ((1,False),(1,True),(2,True),(2,False),(3,True),(4,True)):
                try:t=bind((x,v),depth,keep)
                except (Outside,ValueError,RecursionError):continue
                if not t.uses or t.uses!={*range(len(t.uses))}or t.size>14:continue
                if sum(q.name in ("map_each","keep_each")for q in t.parts())>1:continue
                variants[t.identity]=t
    return variants


def assemble():
    forms={}
    groups=defaultdict(set)
    collection={}
    counts=Counter()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for group,text in sources():
            origin=key(group)
            counts[group[0]]+=1
            try:p=pieces(text)
            except (RecursionError,ValueError,SyntaxError,TypeError):
                counts["unreadable"]+=1
                continue
            collection.setdefault(origin,set()).add(key(text))
            for id,t in p.items():
                groups[id].add(origin)
                forms[id]=t
    rows=[]
    for i,tag in enumerate(sorted(forms)):
        use=sorted(groups[tag])
        if len(use)<3:continue
        t=forms[tag]
        require(Term.read(t.code).identity==t.identity,"Bad translation")
        rows.append(dict(code=t.code,support=len(use),origin=key(use)))
    groups_used={k:sorted(v)for k,v in collection.items()}
    counters=dict(sources=dict(counts),unique_groups=len(collection),total=len(forms),retained=len(rows),
             compound=sum(sum(bool(q.args)for q in Term.read(t["code"]).parts())>1 for t in rows))
    formation=dict(protocol=sha(STUDY),extractor=sha(__file__),groups=groups_used,provenance={
        t["origin"]:sorted(groups[key(t["code"])])for t in rows})
    identity=seal(BASE/"fit.json",formation)
    seal(BASE/"design.json",dict(index=identity,counts=counters,forms=rows))
    print(counters,identity,flush=True)


if __name__=="__main__":assemble()
