"""Emit an integer loop, keeping masks and measured support separate from the recurrence."""
from __future__ import annotations

from collections import defaultdict
import math

from .concepts import Term,Outside,arg
from .motion import unpack,check

RESERVED={"ValueError","isinstance","list","len","int","bool"}


def naming(occupied):
    def name(root):
        v=root
        n=1
        while v in occupied:
            n+=1
            v=root+"_"+str(n)
        occupied.add(v)
        return v
    return name


def summation(terms,den,event,states,fixed):
    # Collect exactly equal monomials. Division stays explicit and lossless.
    coefficients=defaultdict(int)
    for i,k,a in terms:
        if i in fixed:
            a*=fixed[i]
            i=None
        coefficients[i,k]+=a
    common=math.gcd(den,*coefficients.values())
    parts=[]
    for (i,k),coefficient in coefficients.items():
        factor=coefficient//common
        if not factor:continue
        item=[]
        if i is not None:item.append(states[i])
        if k:item.append(event if k==1 else f"{event} ** {k}")
        if abs(factor)!=1 or not item:item.insert(0,str(abs(factor)))
        prefix=(" - "if parts else "-")if factor<0 else (" + "if parts else "")
        parts.append(prefix+" * ".join(item))
    return "".join(parts)or "0",den//common


def recurrence(m,source,names,fresh):
    events=fresh("values")
    event=fresh("event")
    constant={}
    live=[]
    for j,col in enumerate(m.sparse):
        if not col and m.first[j]==0 or col==((j,0,m.divisor),):
            constant[j]=m.first[j]
        else:
            live.append(j)
    states={j:fresh("result" if j==0 else "state_"+str(j))for j in live}
    lines=[f"{events} = {source}",
        f"if not isinstance({events}, list) or len({events}) > 512:",
        '    raise ValueError("Expected at most 512 integer events")']
    if live:
        lhs=", ".join(states[j]for j in live)
        lines.append(lhs+" = "+", ".join(str(m.first[j])for j in live))
    lines.extend([f"for {event} in {events}:",
        f"    if (not isinstance({event}, int) or isinstance({event}, bool)",
        f"            or {event}.bit_length() > 128):",
        '        raise ValueError("Expected an integer event within the measured type limits")'])
    def guarded(terms,den,indent):
        expr,scale=summation(terms,den,event,states,constant)
        if scale==1:return expr
        partial=fresh("numerator")
        lines.extend([indent+partial+" = "+expr,indent+f"if {partial} % {scale}:",
                      indent+'    raise ValueError("Non-integral hidden state")'])
        return partial+" // "+str(scale)
    if live:
        expressions=[guarded(m.sparse[j],m.divisor,"    ")for j in live]
        lines.append("    "+lhs+" = "+", ".join(expressions))
        # Loop state is restricted separately from an externally observable result.
        overflow=" or ".join(f"{v}.bit_length() > 512"for v in states.values())
        lines.extend(["    if "+overflow+":",'        raise ValueError("Internal state limit")'])
    terms=[(j,0,a)for j,a in enumerate(m.readout)if a]
    emitted=guarded(terms,m.scale,"")
    if emitted not in states.values():
        answer=fresh("outcome")
        lines.append(answer+" = "+emitted)
    else:answer=emitted
    lines.extend([f"if {answer}.bit_length() > 128:",'    raise ValueError("Output limit")'])
    return lines,answer


def body(name,names,t):
    from .python_edge import render
    fresh=naming({*names,name,*RESERVED})
    bindings=list(names)
    output=[]
    allocated={}
    def bind(v):
        if v.name in ("history","accumulate","from_first"):
            if v.identity in allocated:return allocated[v.identity]
            check(len(bindings)<14,"Too many temporary states")
            inner=bind(v.args[0])
            source=render(inner,bindings)
            check(len(bindings)<14,"Too many temporary states")
            if v.name=="history":
                lines,answer=recurrence(unpack(v.atom),source,bindings,fresh)
            else:
                from .fold import render_loop
                lines,answer=render_loop(v,source,bindings,fresh)
            output.extend(lines)
            allocated[v.identity]=arg(len(bindings))
            bindings.append(answer)
            return allocated[v.identity]
        if v.name in ("choose","map_each","keep_each"):
            check(not any(r.name in ("history","accumulate","from_first")for branch in v.args[1:]for r in branch.parts()),
                  "A conditional loop must stay conditional")
        return Term(v.name,tuple(bind(c)for c in v.args),v.atom)
    result=bind(t)
    output.append("return "+render(result,tuple(bindings)))
    return output
