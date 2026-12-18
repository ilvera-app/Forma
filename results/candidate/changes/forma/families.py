"""Share recovered expression structure between program changes and anonymous forecasting."""
from __future__ import annotations

import ast
import itertools
from functools import cached_property,lru_cache
import math
from collections import Counter
import numpy as np
from .paths import MODELS,read,sha,key,require
from .concepts import Term,execute,shape,kind,arg
from .amend import Program,validate
from .python_edge import render
from . import lab
from .repair import Proposal,approved
from .requirements import examine


class Families:
    def __init__(self):
        f=MODELS/"families.json"
        self.identity=sha(f)
        source=read(f)
        self.items=[]
        for r in source["records"]:
            t=Term.read(r["relation"])
            require(r["count"]>=3 and t.size==r["size"]and t.uses==set(range(r["roles"])),
                    "Malformed learned relationship")
            self.items.append((t,r))

    @lru_cache(maxsize=256)
    def related(self,role):
        rows=[]
        for t,r in self.items:
            local=r["contexts"].get(role,0)
            prior=math.log1p(r["count"])
            evidence=math.log1p(local)
            weight=.55*prior+1.1*evidence-.28*math.log1p(t.size)
            rows.append((weight,t,r))
        return sorted(rows,key=lambda x:-x[0])

    def suggest(self,columns,slots,limit=64):
        """Propose operations using arity and structural recurrence only."""
        require(slots>0 and len(columns)==slots,"Input layout")
        used=set()
        offered=0
        for weight,t,r in self.related("Return.value"):
            if r["roles"]>min(2,slots):continue
            for ids in itertools.permutations(range(slots),r["roles"]):
                v=t.substitute(tuple(arg(i)for i in ids))
                if v.identity in used:continue
                used.add(v.identity)
                yield dict(plan=v.code,occurrences=r["count"],binding=ids,priority=weight,
                           parent=t.identity,source=self.identity)
                offered+=1
                if offered>=limit:return

    def edits(self,source,target,profile,measure,expected,budget,*,blocked=(),requirements=(),bindings=()):
        """Try familiar relationships on different local participants, with no answer lookup."""
        if budget<=0:return [],{}
        p=Program(source,target)
        support=measure.calls
        params={a.arg:i for i,a in enumerate(p.target.args.args)}
        known=set(blocked)
        pool=[]
        for k,n in enumerate(p.nodes):
            if not isinstance(n,(ast.Name,ast.BinOp,ast.Call,ast.Subscript,ast.Compare,ast.UnaryOp)):continue
            if not isinstance(getattr(n,"ctx",ast.Load()),ast.Load):continue
            if isinstance(n,ast.Name)and n.id not in p.bindings:continue
            parent=p.parent[n]
            label=p.field[n]
            if label in ("func","targets","target","format_spec"):continue
            if isinstance(parent,(ast.arguments,ast.keyword,ast.FormattedValue)):continue
            if n.end_lineno!=n.lineno:continue
            role=type(parent).__name__+"."+label
            text=p.text(n)
            if len(text)>120 or "\n"in text:continue
            visible=profile["lines"].get(n.lineno)
            coverage=visible["suspicion"]if visible else 0.
            existing={v.id for v in ast.walk(n)if isinstance(v,ast.Name)}
            other=[a for a in p.neighborhood(n)if a not in existing]
            if isinstance(n,ast.Name)and n.id in params:
                values=[row[params[n.id]]for row in support if params[n.id]<len(row)]
            elif isinstance(parent,ast.Return)and sum(isinstance(m,ast.Return)for m in p.nodes)==1:
                values=[v["value"]for v in measure.results if v["ran"]]
            else:values=[]
            for score,t,data in self.related(role)[:36]:
                if t.name=="input"or (data["roles"]==2 and not other):continue
                if data["roles"]==1:sets=[()]
                else:sets=[(v,)for v in other[:3]]
                for bindings2 in sets:
                    # Filter only type incompatibilities, without using desired outcomes.
                    if len(values)==len(support)and values and all(v is not None for v in values):
                        cells=[(x,)for x in values]
                        if bindings2:
                            i=params.get(bindings2[0])
                            if i is None or any(i>=len(row)for row in support):cells=[]
                            else:cells=[(x,row[i])for x,row in zip(values,support)]
                        if cells:
                            try:
                                if execute(t,cells)is None:continue
                            except (ValueError,TypeError,OverflowError):continue
                    try:
                        new=render(t,("("+text+")",*bindings2))
                    except (ValueError,TypeError,IndexError):continue
                    if new==text or len(new)>170:continue
                    risk=1+.09*t.size
                    start=len(p.actions)
                    p.add(n,new,"sequence",risk)
                    if len(p.actions)==start:continue
                    action=p.actions[-1]
                    gain=score+2.35*coverage-.15*p.depth[n]
                    pool.append((gain,coverage,k,t.identity,action,bindings2))
            if len(pool)>6500:break
        pool.sort(key=lambda t:(-t[0],t[2],t[3]))
        sites=Counter()
        terms=Counter()
        choice=[]
        ancestry={}
        for maximum in (1,2,4,8):
            for score,exposure,site,learned,action,names in pool:
                if sites[site]>=maximum or terms[learned]>=maximum+1 or action.identity in ancestry:continue
                try:
                    code=validate(source,action)
                    if approved(code)in known:continue
                    tree=lab.limits(code,target)
                    node=next(i for i in tree.body if isinstance(i,ast.FunctionDef)and i.name==target)
                    limits=examine(ast.unparse(node),requirements,bindings)
                    if not limits["permitted"]:continue
                except (ValueError,SyntaxError,RecursionError,TypeError,OverflowError):continue
                known.add(approved(code))
                proposal=Proposal(action,code,.0,exposure,np.zeros(48,dtype="f"),limits,exposure>0.)
                choice.append(proposal)
                sites[site]+=1
                terms[learned]+=1
                ancestry[proposal.id]=dict(derived=learned,extra_roles=len(names),weight=score,
                                            revision=self.identity,decision="learned context")
                if len(choice)>=budget:return choice,ancestry
        return choice,ancestry


@lru_cache(maxsize=1)
def families():return Families()
