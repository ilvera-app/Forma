"""Discover recurrent, alpha-renamed expression relationships from inert fit projects."""
from __future__ import annotations

import ast
from collections import defaultdict, Counter
import itertools,math
from pathlib import Path
import sys
import time

from .teaching_source import inputs,REPORT as DATA
from .outcomes import successes
from forma import python_edge,concepts
from forma.concepts import arg,simplify
from forma.python_edge import _lower,render,CALL
from forma.paths import MODELS,HOME,read,sha,key,require,seal

PROTOCOL=Path(__file__).with_name("REUSE.md")
REPORT=HOME/"results"/"composition"
KNOWN=set(CALL.values())|{"abs","str","range","list","int"}


def scan(text):
    tree=ast.parse(text)
    for parent in ast.walk(tree):
        for label,field in ast.iter_fields(parent):
            for node in field if isinstance(field,list)else(field,):
                if not isinstance(node,ast.expr)or isinstance(node,(ast.Name,ast.Constant,ast.Attribute)):continue
                if not isinstance(getattr(node,"ctx",ast.Load()),ast.Load):continue
                cells=list(ast.walk(node))
                if len(cells)>30:continue
                if any(isinstance(v,ast.Constant) and not (type(v.value)is int and abs(v.value)<=4 or
                    type(v.value)is bool or v.value in (""," ","\n",",",".","_","-"))for v in cells):continue
                names=tuple(dict.fromkeys(v.id for v in cells if isinstance(v,ast.Name)and v.id not in KNOWN))
                if not (1<=len(names)<=2):continue
                try:
                    value=simplify(_lower(node,{n:arg(i)for i,n in enumerate(names)}))
                    require(1<value.size<=9 and value.depth<=5 and value.uses==set(range(len(names))),"Shape")
                    # An ordinary source printer must exist for all discovered candidates.
                    render(value,names)
                except (ValueError,TypeError,IndexError,RecursionError):continue
                yield value,type(parent).__name__+"."+label,names


def corpus():
    for name,r in inputs("fit"):
        yield name,"project/"+r["shape"],r["body"]
    for row,_ in successes("fit"):
        yield "teaching programs","fit/"+key(row["subject"]),row["code"]


def run():
    visits=Counter()
    counts=Counter()
    rules={}
    subjects=defaultdict(set)
    sources=defaultdict(Counter)
    contexts=defaultdict(Counter)
    begin=time.perf_counter()
    for origin,case,src in corpus():
        visits[origin]+=1
        for t,context,names in scan(src):
            ident=t.identity
            counts[ident]+=1
            subjects[ident].add(case)
            sources[ident][origin]+=1
            contexts[ident][context]+=1
            rules[ident]=dict(relation=t.code,roles=len(names),size=t.size)
    data=[]
    for ident,freq in counts.most_common():
        if len(subjects[ident])<3:continue
        row=dict(**rules[ident],seen=freq,contexts=dict(contexts[ident]),count=len(subjects[ident]),
                 evidence=key(sorted(subjects[ident])),families=dict(sources[ident]))
        data.append(row)
    result=dict(records=data,source=key(visits),extracted=len(rules),files=dict(visits),
             visits=sum(counts.values()),training=sha(DATA/"sources.json"),reader=sha(python_edge.__file__),
             operators=sha(concepts.__file__),script=sha(__file__),contract=sha(PROTOCOL))
    seal(MODELS/"families.json",result)
    seal(REPORT/"inventory.json",dict(version=sha(MODELS/"families.json"),patterns=len(data),
         sizes=Counter(str(r["size"])for r in data),parameters=Counter(str(r["roles"])for r in data),
         groups=dict(visits),all_forms=len(rules),usage=sum(counts.values())))
    print("extracted",len(rules),"kept",len(data),"observed",sum(counts.values()),round(time.perf_counter()-begin,2))


if __name__=="__main__":
    run()
