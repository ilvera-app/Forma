"""Read local base snapshots for repair denoising. No tests or later changes are exposed."""
from __future__ import annotations

import ast
from collections import Counter
import itertools
from pathlib import Path
import random
import textwrap
import time

from .revisions import git,objects,OUTPUT,SPLIT
from .migrations import suitable
from forma.project import parse_python
from forma.paths import STATE,HOME,read,sha,key,require,seal,atomic,canonical,digest

OUT=STATE/"repair-fit"
REPORT=HOME/"results"/"denoise"
PLAN=Path(__file__).with_name("REPAIR_TRAINING.md")


def fingerprint(f):
    names={}
    cells=[]
    for node in ast.walk(f):
        if isinstance(node,(ast.Name,ast.arg)):
            x=getattr(node,"id",getattr(node,"arg",None))
            cells.append(("role",names.setdefault(x,len(names))))
        elif isinstance(node,ast.Constant):
            cells.append(("constant",type(node.value).__name__))
        else:cells.append(type(node).__name__)
    return key(cells)


def roots(project):
    changes=read(OUTPUT/f"{project}.json")["changes"]
    require(changes,"No historical version")
    base=min(changes,key=lambda x:x["date"])["parent"]
    tree=git(project,"ls-tree","--full-tree","-rz",base)
    paths=[]
    for row in tree.split(b"\0"):
        if not row:continue
        info,file=row.split(b"\t",1)
        mode,t,oid=info.decode().split()
        file=file.decode("utf8","replace")
        if t=="blob"and mode.startswith("100")and file.endswith(".py")and suitable(file):
            paths.append((file,oid))
    paths.sort()
    random.Random(int(key(project)[:8],16)).shuffle(paths)
    return base,paths


def examples(project,limit,seen):
    base,files=roots(project)
    history=Counter(files=len(files))
    saved=[]
    with objects(project)as get:
        for path,oid in files:
            if len(saved)>=limit:break
            raw=get(oid,220000)
            if not raw:continue
            try:text=raw.decode()
            except UnicodeError:continue
            tree=parse_python(text)
            if not tree:continue
            history["read"]+=1
            lines=text.splitlines()
            for f in ast.walk(tree):
                if not isinstance(f,ast.FunctionDef)or f.decorator_list:continue
                history["functions"]+=1
                if f.end_lineno-f.lineno>65 or f.end_lineno-f.lineno<2:continue
                if sum(1 for _ in ast.walk(f))not in range(19,166):continue
                if any(isinstance(n,(ast.With,ast.AsyncWith,ast.AsyncFor,ast.ClassDef))for n in ast.walk(f)):continue
                if not any(isinstance(n,(ast.BinOp,ast.Compare,ast.Subscript,ast.BoolOp,ast.AugAssign))
                           for n in ast.walk(f)):continue
                code=textwrap.dedent("\n".join(lines[f.lineno-1:f.end_lineno]))+"\n"
                if not code.isascii()or len(code)>3500:continue
                check=parse_python(code)
                if not check or len(check.body)!=1 or not isinstance(check.body[0],ast.FunctionDef):continue
                signature=fingerprint(check.body[0])
                if signature in seen:
                    history["repeat"]+=1
                    continue
                seen.add(signature)
                saved.append(dict(source=key([project,base,path,oid,f.lineno]),shape=signature,body=code,
                                  path=path,version=oid,line=f.lineno))
                if len(saved)>=limit:break
    pin=seal(OUT/"data"/(project+".json"),saved)
    return dict(project=project,base=base,n=len(saved),details=dict(history),pin=pin)


def collect():
    seen=set()
    inventory={}
    then=time.perf_counter()
    for part in ("fit","development"):
        data=[]
        for project in SPLIT[part]:
            item=examples(project,1200 if part=="fit"else 500,seen)
            data.append(item)
            print(part,project,item["n"],round(time.perf_counter()-then,2),flush=True)
        inventory[part]=data
    seal(REPORT/"sources.json",dict(files=inventory,script=sha(__file__),contract=sha(PLAN)))


def inputs(part,projects=None):
    info=read(REPORT/"sources.json")
    for item in info["files"][part]:
        name=item["project"]
        if projects and name not in projects:continue
        path=OUT/"data"/(name+".json")
        require(sha(path)==item["pin"],"Different training project")
        for r in read(path):yield name,r


if __name__=="__main__":
    collect()
