"""Independent, inert source selection for the missing-module comparison."""
from __future__ import annotations

import ast
from collections import Counter,defaultdict
from hashlib import sha1
import json
import math
import re
from pathlib import Path
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen,Request
from urllib.error import URLError

from forma.paths import read,key,digest,require,sha,seal,atomic,HOME,STATE

ROOT=STATE/"practice"
OUT=HOME/"results"/"practice"
PIN="944fb2e40c176e485afb3ba048a78f730282165f"
STUDY=Path(__file__).with_name("PRACTICE.md")
URL=f"https://raw.githubusercontent.com/exercism/python/{PIN}/"


def load(address,limit):
    for attempt in range(3):
        try:
            with urlopen(Request(address,headers={"User-Agent":"Local evaluation of programming exercises/1.0"}),
                           timeout=25) as fp:
                raw=fp.read(limit+1)
            require(len(raw)<=limit,"Unexpected download size")
            return raw
        except (URLError,TimeoutError,ConnectionError):
            if attempt==2:raise
            time.sleep(2**attempt)


def fetch():
    raw=json.loads(load("https://api.github.com/repos/exercism/python/git/trees/"+PIN+"?recursive=1",4000000))
    require(raw["sha"]==PIN and not raw["truncated"],"Incomplete source manifest")
    roster=[k for k in raw["tree"]if k["path"].startswith("exercises/practice/")and
                   k["path"].endswith("_test.py")and k["type"]=="blob"]
    license_=next(k for k in raw["tree"]if k["path"]=="LICENSE")
    require(len(roster)==144,"Different catalogue")
    def store(t):
        label=t["path"]
        j=key([t["sha"],label])
        require(re.fullmatch(r"exercises/practice/[\w-]+/[\w-]+_test\.py",label)or label=="LICENSE",
                      "Unexpected source path")
        f=ROOT/"outside"/((j+".txt")if label!="LICENSE"else "LICENSE.txt")
        text=f.read_bytes()if f.exists()else load(URL+label,700000)
        require(len(text)==t["size"]and sha1(b"blob "+str(len(text)).encode()+b"\0"+text).hexdigest()==t["sha"],
                           "Source identity differs")
        if not f.exists():atomic(f,text)
        return dict(id=j,path=label,sha=sha(f),source=t["sha"])
    license_info=store(license_)
    rows=[]
    with ThreadPoolExecutor(max_workers=3)as workers:
        for i,k in enumerate(workers.map(store,roster),1):
            rows.append(k)
            if i%30==0:print("tests",i,flush=True)
    print(seal(OUT/"data.json",dict(version=PIN,license=license_info,source=URL,items=rows,contract=sha(STUDY))))


def supported(z,depth=0):
    return type(z)is int and z.bit_length()<=128 or type(z)is float and math.isfinite(z) or type(z)is bool or (
       type(z)is str and len(z)<=(128 if depth else 4096))or (not depth and type(z)is list and
       len(z)<=512 and all(supported(v,1)for v in z))


def parse_test(t,imported):
    if not isinstance(t,ast.FunctionDef)or not t.name.startswith("test")or t.decorator_list:return
    statements=t.body[1:]if ast.get_docstring(t,clean=False)is not None else t.body
    if len(statements)!=1 or not isinstance(statements[0],ast.Expr):return
    f=statements[0].value
    if not (isinstance(f,ast.Call)and isinstance(f.func,ast.Attribute)and isinstance(f.func.value,ast.Name)
         and f.func.value.id=="self"and f.func.attr in ("assertEqual","assertListEqual")and
         len(f.args)==2 and not f.keywords):return
    call,answer=f.args
    if isinstance(answer,ast.Call)and not isinstance(call,ast.Call):answer,call=call,answer
    if not (isinstance(call,ast.Call)and isinstance(call.func,ast.Name)and call.func.id in imported and
           not call.keywords and 1<=len(call.args)<=12):return
    try:
        args=[ast.literal_eval(q)for q in call.args]
        value=ast.literal_eval(answer)
        if not supported(value)or not all(map(supported,args)):return
        if f.func.attr=="assertListEqual"and type(value)is not list:return
        return call.func.id,args,value
    except (ValueError,TypeError,SyntaxError,RecursionError):return


def divide(source):
    name=Path(source["path"]).name
    expected=name[:-len("_test.py")]
    data=ROOT/"outside"/(source["id"]+".txt")
    require(sha(data)==source["sha"],"File changed")
    text=data.read_text("utf-8-sig")
    try:module=ast.parse(text)
    except SyntaxError:return None,"unsupported Python syntax"
    symbols={}
    for stmt in module.body:
        if isinstance(stmt,ast.ImportFrom) and stmt.level==0 and stmt.module==expected:
            for field in stmt.names:
                if not field.asname and field.name!="*":symbols[field.name]=stmt
    if not symbols:return None,"no matching direct function import"
    records=defaultdict(dict)
    skipped=set()
    for c in module.body:
        if not isinstance(c,ast.ClassDef):continue
        for method in c.body:
            pair=parse_test(method,symbols)
            if not pair:continue
            label,args,value=pair
            tag=key(args)
            old=records[label].get(tag)
            if old and key(old[1])!=key(value):skipped.add(label)
            records[label][tag]=(args,value,method,c)
    possible=[s for s,q in records.items()if s not in skipped and len(q)>=5 and
                    len({len(v[0])for v in q.values()})==1]
    if not possible:return None,"fewer than five unambiguous supported calls"
    best=min(possible,key=lambda v:(-len(records[v]),v))
    pool=records[best]
    ordered=sorted(pool)
    cut=min(18,max(3,int(len(pool)*.6)),len(pool)-2)
    selected=ordered[:cut]
    withheld=ordered[cut:cut+64]
    by_class=defaultdict(list)
    for tag in selected:
        _,_,stmt,cl=pool[tag]
        by_class[cl].append(stmt)
    # Copy only the test statements selected above. Preserve indentation and the original source.
    head=ast.get_source_segment(text,symbols[best])
    result="import unittest\n"+head+"\n"
    lines=text.splitlines()
    for cls,tests in by_class.items():
        result+=f"\n\nclass {cls.name}(unittest.TestCase):\n"
        for method in sorted(tests,key=lambda x:x.lineno):
            result+="\n".join(lines[method.lineno-1:method.end_lineno])+"\n\n"
    try:tree=ast.parse(result)
    except SyntaxError:return None,"unsupported test indentation"
    identities=set()
    for cls in tree.body:
        if not isinstance(cls,ast.ClassDef):continue
        for method in cls.body:
            q=parse_test(method,symbols)
            require(q and q[0]==best,"Unselected test entered exercise")
            identities.add(key(q[1]))
    require(identities==set(selected)and not identities.intersection(withheld),"Overlapping calls")
    public=dict(task="Implement "+best+" using the local tests.",path=name,source=result)
    private=dict(name=best,path=expected+".py",initial=[pool[x][:2]for x in selected],
                    hidden=[pool[x][:2]for x in withheld])
    return (public,private),None

def split():
    record=read(OUT/"data.json")
    require(record["version"]==PIN and record["contract"]==sha(STUDY),"Study changed")
    summary=[]
    for src in record["items"]:
        code=src["id"]
        solution,skip=divide(src)
        item=dict(id=code,skip=skip)
        if solution:
            public,private=solution
            item.update(question=seal(ROOT/"questions"/(code+".json"),public),
                 evaluation=seal(ROOT/"later"/(code+".json"),private),visible=len(private["initial"]),
                 unseen=len(private["hidden"]))
        summary.append(item)
    print(Counter(r["skip"]for r in summary),sum(r.get("visible",0)for r in summary),
          sum(r.get("unseen",0)for r in summary),flush=True)
    print(seal(OUT/"population.json",dict(source=sha(OUT/"data.json"),code=sha(__file__),
        record=sorted(summary,key=lambda x:x["id"]))))


if __name__=="__main__":
    if sys.argv[1]=="get":fetch()
    if sys.argv[1]=="split":split()
