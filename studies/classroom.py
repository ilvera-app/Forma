"""Assign an entire anonymous set and expose literal tests, without a proposed solution."""
from __future__ import annotations

import ast
from collections import Counter,defaultdict
import math
from pathlib import Path
import sys
import time

from forma import lab
from forma.paths import read,key,digest,require,sha,seal,canonical,HOME,MODELS
from forma.project import parse_python
from .public_data import SOURCE,REPORT,corpus
from .contest import normalized

FOLDER=SOURCE/"student"
DEST=REPORT/"student"
STUDY=Path(__file__).with_name("STUDENT.md")
COUNT=(575,435,308,357,108)
UNITS=8


def questions(z,i):
    group=f"data/question_{i}/"
    tests=sorted(m for m in z.namelist()if m.startswith(group+"ans/input_") and m.endswith(".txt"))
    visible={}
    private={}
    usable=defaultdict(list)
    exclusions=[]
    for path in tests:
        try:
            t=ast.parse(z.read(path),mode="eval").body
            require(isinstance(t,ast.Call)and isinstance(t.func,ast.Name)and not t.keywords,"Unsupported form")
            args=[ast.literal_eval(q)for q in t.args]
            answer=ast.literal_eval(z.read(path.replace("/input_","/output_")).decode().strip())
            record=lab.typed_rows([(args,answer)])[0]
        except (ValueError,SyntaxError,KeyError,RecursionError):
            exclusions.append(path)
            continue
        usable[t.func.id].append((key(["student",i,path.split("/")[-1]]),record))
    for k,values in usable.items():
        first=min(math.ceil(.6*len(values)),len(values)-1)
        require(first>0 and len({len(v[1][0])for v in values})==1,"Unknown arity or no holdout")
        observations=[r for pos,r in sorted(values)]
        visible[k]=observations[:first]
        private[k]=observations[first:]
    return visible,private,exclusions


def schedule():
    assignment=[]
    calls={}
    hidden={}
    missing=[]
    with corpus("student") as z:
        for i,count in enumerate(COUNT,1):
            prefix=f"data/question_{i}/code/wrong/"
            programs=sorted(p for p in z.namelist()if p.startswith(prefix)and p.endswith(".py"))
            require(len(programs)==count,"Schedule changed")
            public,reserved,exclusions=questions(z,i)
            missing+=exclusions
            calls[str(i)]=public
            hidden[str(i)]=reserved
            assignment.extend(dict(id=key(["student",p]),question=i,member=p)for p in programs)
            print(i,count,{t:(len(public[t]),len(reserved[t]))for t in public})
    require(len(missing)==8 and len(assignment)==len({v["id"]for v in assignment})==sum(COUNT),"Coverage")
    roster=sorted(assignment,key=lambda v:v["id"])
    payload=dict(calls=calls,students=roster,exclusions=missing)
    register=dict(public=seal(FOLDER/"questions.json",payload),reserved=seal(FOLDER/"reserved.json",hidden),
                  count=COUNT,source=sha(SOURCE/"student.zip"),script=sha(__file__),contract=sha(STUDY),
                  offered=sum(len(v)for pair in calls.values()for v in pair.values()),
                  private=sum(len(v)for pair in hidden.values()for v in pair.values()),missing=len(missing))
    print("roster",seal(DEST/"register.json",register))


def projection(raw,targets):
    """Treat the unit as functions and safe imports. Do not copy executable module fixtures."""
    require(len(raw)<=65536,"Large source")
    text=raw.decode("utf-8-sig").replace("\r\n","\n").replace("\r","\n")
    tree=parse_python(text)
    require(tree,"Parse failure")
    require(sum(1 for _ in ast.walk(tree))<=4500,"Large program")
    keep=[]
    removed=[]
    for j,node in enumerate(tree.body):
        if isinstance(node,(ast.Import,ast.ImportFrom,ast.FunctionDef)) or (
                j==0 and isinstance(node,ast.Expr)and isinstance(node.value,ast.Constant)
                and isinstance(node.value.value,str)):
            keep.append(node)
        else:removed.append(type(node).__name__)
    require(keep,"No supported definitions")
    names=[k.name for k in keep if isinstance(k,ast.FunctionDef)]
    require(len(names)==len(set(names)),"Redefined function")
    for subject,batch in targets.items():
        functions=[n for n in keep if isinstance(n,ast.FunctionDef)and n.name==subject]
        require(len(functions)==1,"Absent target")
        a=functions[0].args
        n=len(a.posonlyargs)+len(a.args)
        size=len(batch[0][0])
        require(n-len(a.defaults)<=size and (size<=n or a.vararg)and all(v is not None for v in a.kw_defaults),
                "Unsupported signature")
    # Keep untouched bytes when possible. A projection is a different object, never a full submission claim.
    tree.body=keep
    if removed:
        text=ast.unparse(tree)+"\n"
        require(ast.dump(parse_python(text))==ast.dump(tree),"Projection failed")
    for name in targets:lab.limits(text,name)
    return dict(source=text,projection=removed,earlier=digest(raw),syntax=normalized(tree),
                exact_tree=key(ast.dump(tree)))


def prepare(index):
    meta=read(DEST/"register.json")
    source=FOLDER/"questions.json"
    require(sha(source)==meta["public"] and sha(STUDY)==meta["contract"]and sha(__file__)==meta["script"],
            "Evidence changed")
    question=read(source)
    rows=[]
    with corpus("student")as z:
        for entry in question["students"][index::UNITS]:
            task=str(entry["question"])
            pub=question["calls"][task]
            raw=z.read(entry["member"])
            try:
                base=projection(raw,pub)
                item=dict(**base,public=pub)
            except (ValueError,SyntaxError,UnicodeError,TypeError,OverflowError,RecursionError,AttributeError)as e:
                item=dict(unavailable=str(e)[:90],earlier=digest(raw))
            rows.append(dict(id=entry["id"],**item))
    tag=seal(FOLDER/f"set-{index}.json",rows)
    seal(DEST/f"set-{index}.json",dict(source=meta["public"],inputs=tag,script=sha(__file__),
             reasons=dict(Counter(r.get("unavailable","available")for r in rows))))
    print(index,len(rows),sum("unavailable"not in r for r in rows),tag)


def examples(index):
    file=FOLDER/f"set-{index}.json"
    receipt=read(DEST/f"set-{index}.json")
    require(sha(file)==receipt["inputs"]and receipt["source"]==sha(FOLDER/"questions.json"),"Changed public questions")
    return read(file)


if __name__=="__main__":
    if sys.argv[1]=="schedule":schedule()
    if sys.argv[1]=="prepare":
        for i in range(UNITS):prepare(i)
