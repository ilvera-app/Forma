"""Independent differential stress only. This is not an official EvalPlus benchmark score.

Read the public v0.2.0 MbppPlus task release after freezing all earlier output.
Pass only small, screened reference functions and the fixed generated units to
CPython inside WASI. Exact types and values, with matching task names, are
deliberately stricter than some official tolerances. Never import either source.
"""
from __future__ import annotations

import ast
import gzip
import json
import random
import sys
import urllib.request
from collections import Counter

from forma.paths import STATE,HOME,read,sha,key,save,seal,require,digest,atomic,component_name,canonical
from forma.targets import guest,Unit
from forma.concepts import Term,same
from forma.python_edge import identifier
from .retest import BASE,PUBLIC,RESERVED

DEST=STATE/"evaluation/reserved/MbppPlus.jsonl.gz"
ORIGIN="https://github.com/evalplus/mbppplus_release/releases/download/v0.2.0/MbppPlus.jsonl.gz"
EXPECTED="af43697e8791c4c149bdfd6b489d8b5412507551ac20e28a439f650b8225db63"


def load():
    if not DEST.exists():
        req=urllib.request.Request(ORIGIN,headers={"User-Agent":"Forma-evaluation"})
        with urllib.request.urlopen(req,timeout=30)as f:
            data=f.read(336033)
        require(len(data)==336032 and digest(data)==EXPECTED,"Different test release")
        atomic(DEST,data)
    require(sha(DEST)==EXPECTED,"Inconsistent test release")
    rows={int(t["task_id"].split("/")[-1]):t for t in map(json.loads,gzip.decompress(DEST.read_bytes()).splitlines())}
    require(len(rows)==378,"Wrong partition")
    return rows


def review(code,name):
    tree=ast.parse(code)
    require(len(code)<20000 and identifier(name),"Unexpected definition")
    allow={"math","collections","functools","itertools","typing","re","string","operator","heapq","bisect","statistics"}
    for node in tree.body:
        require(isinstance(node,(ast.FunctionDef,ast.Import,ast.ImportFrom)),"Unsupported module")
    require(sum(isinstance(k,ast.FunctionDef)and k.name==name for k in tree.body)==1,"Ambiguous target")
    for node in ast.walk(tree):
        if isinstance(node,ast.Import):
            require(all(n.name in allow for n in node.names),"Unavailable library")
        if isinstance(node,ast.ImportFrom):
            require(not node.level and node.module in allow,"Unavailable import")
        if isinstance(node,ast.Name):
            require(not node.id.startswith("__") and node.id not in {"eval","exec","open","globals","locals",
                     "compile","input","getattr","setattr","delattr","vars","breakpoint","print","help"},
                     "Outside guest policy")
        if isinstance(node,ast.Attribute):
            require(not node.attr.startswith("_"),"Unsupported method")
        if isinstance(node,ast.FunctionDef):
            require(not node.decorator_list,"Unsupported decorator")


def run_reference(program,name,rows):
    """Treat all source as data until it is in a fresh guest. Never expose a host path."""
    review(program,name)
    require(0<len(rows)<=1200 and len(canonical(rows))<500000,"Large challenge")
    script=f"""import json
ns={{}}
exec({program!r},ns)
call=ns[{name!r}]
out=[]
for args in {rows!r}:
    try:
        v=call(*args)
        if type(v) not in (int,bool,float,str,list):
            out.append([0,'unrepresented'])
        else:
            out.append([1,v])
    except BaseException as e:
        out.append([0,type(e).__name__])
print(json.dumps(out,ensure_ascii=True,allow_nan=False,separators=(',',':')))
"""
    status,out,err,used=guest()._run(script)
    require(status=="ran","Guest "+status)
    values=json.loads(out)
    require(isinstance(values,list)and len(values)==len(rows),"Missing challenge output")
    return values,dict(source=digest(program.encode()),guest=digest(script.encode()),answers=digest(out),fuel=used)


def test(source,attempt,item,more):
    name=source["entry_point"]
    require(name==item["name"]==attempt["name"],"Different entry point")
    if attempt.get("term"):
        u=Unit(name,attempt["parameters"],Term.read(attempt["term"]),[])
        require(u.text()==attempt["program"],"Prediction changed")
    old=[*item["rows"],*more]
    keep={key(a)for a,b in old}
    fresh=[]
    for args in source["plus_input"]:
        if key(args) not in keep:
            fresh.append(args)
            keep.add(key(args))
    require(len(fresh)>0,"No fresh calls")
    x=[a for a,y in old]+fresh
    actual,measure=run_reference(attempt["program"],name,x)
    reference,proof=run_reference(source["canonical_solution"],name,x)
    require(all(g and same(v,y)for (_,y),(g,v)in zip(old,reference[:len(old)])),
            "Reference disagrees with original base")
    require(all(v[0]for v in reference),"Unsupported reference result")
    require(all(len(r)==len(x[0]) for r in x),"Inconsistent invocation")
    base=all(g and same(v,y)for (_,y),(g,v)in zip(old,actual[:len(old)]))
    fail=[i for i in range(len(old),len(x))if not actual[i][0] or not same(actual[i][1],reference[i][1])]
    counter=next((dict(inputs=x[i],expected=reference[i][1],got=actual[i][1]) for i in fail
                  if len(canonical([x[i],reference[i],actual[i]]))<360),None)
    return dict(base=base,added=len(fresh),failed=len(fail),passed=base and not fail,
                  example=counter,proof=proof,observation=measure)


def grade(name):
    name=component_name(name)
    src=STATE/"evaluation"/name/"forecasts.json"
    dest=HOME/"results"/name
    require(sha(src)==read(dest/"whole.json")["summary"]["choices"],"Unfrozen forecasts")
    public={r["id"]:r for r in read(PUBLIC)}
    later={r["id"]:r["later"]for r in read(RESERVED)}
    rows=load()
    observed=[]
    for attempt in read(src):
        i=attempt["id"]
        if i not in rows:
            continue
        r=dict(id=i,attempted=attempt["decided"])
        if attempt["decided"]:
            try:
                reply=test(rows[i],attempt,public[i],later[i])
                r.update(reply)
            except (TypeError,ValueError,RecursionError,SyntaxError)as err:
                r["unavailable"]=str(err)[:110]
        observed.append(r)
    sizes=dict(overlap=len(observed),submitted=sum(r["attempted"]for r in observed),
               suitable=sum("passed"in r for r in observed),
               basic=sum(bool(r.get("base"))for r in observed),
               thorough=sum(bool(r.get("passed"))for r in observed),
               added=sum(r.get("added",0)for r in observed))
    print(sizes,Counter(r["unavailable"]for r in observed if r.get("unavailable")))
    save(dest/"additional.json",dict(summary=sizes,results=observed,upstream=ORIGIN,pin=EXPECTED,
              model_outputs=sha(src),script=sha(__file__),status="retrospective differential comparison only"))


if __name__=="__main__":
    for name in sys.argv[1:]:
        grade(name)
