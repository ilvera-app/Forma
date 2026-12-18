"""Isolate one-line real changes without offering their solutions to the worker."""
from __future__ import annotations

import ast
from collections import Counter,defaultdict
import difflib
import re
import sys
import time
import json

from .workshop import ROOT,REPORT,REPOS,git,objects,suitable,files
from forma.contracts import Collection,project_function,EXCEPTIONS
from forma.project import Project,parse_python
from forma.paths import seal,sha,read,key,digest,require,canonical,save

HERE=ROOT/"historical"
DEST=REPORT/"historical"


def series(name):
    lines=git(name,"log",REPOS[name][1],"--no-merges","--no-renames","--no-ext-diff","--no-textconv",
              "--raw","--no-abbrev","--diff-filter=M","--format=!%H %P %aI","--max-count=3000",
              "--","*.py").decode("utf8","replace")
    state=None
    for line in lines.splitlines():
        if line.startswith("!"):
            record=line[1:].split()
            state=record if len(record)==3 else None
        elif state and line.startswith(":"):
            parts=line.split("\t")
            if len(parts)!=2:continue
            meta,path=parts
            mode,other,before,after,operation=meta[1:].split()
            if operation=="M" and mode.startswith("100") and other.startswith("100"):
                yield dict(name=name,commit=state[0],parent=state[1],date=state[2],path=path,
                           before=before,after=after)


def body(node):
    statements=node.body[1:] if ast.get_docstring(node,clean=False) is not None else node.body
    return [s.strip()for item in statements for s in ast.unparse(item).splitlines() if s.strip()]


def change(before,after):
    a=body(before)
    b=body(after)
    if a==b:return None
    diff=difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes()
    different=[r for r in diff if r[0]!="equal"]
    if len(different)!=1:return None
    kind,i,j,x,y=different[0]
    if j-i>1 or y-x>1:return None
    return kind


def functions(tree):
    return {f.name:f for f in tree.body if isinstance(f,ast.FunctionDef)
            and not f.decorator_list and not f.name.startswith(("test","__"))}


def catalogue(name):
    start=time.monotonic()
    commits=set()
    counts=Counter()
    changed={}
    with objects(name)as get:
        for i,row in enumerate(series(name)):
            commits.add(row["commit"])
            counts["file_pairs"]+=1
            path=row["path"]
            if not suitable(path)or path.startswith("tests/")or path.endswith("__init__.py"):continue
            counts["ordinary_pairs"]+=1
            try:
                old=get(row["before"]).decode()
                new=get(row["after"]).decode()
                if len(old)>120000 or len(new)>120000:continue
                a,b=parse_python(old),parse_python(new)
                if not a or not b:continue
                earlier,later=functions(a),functions(b)
            except EXCEPTIONS:
                counts["unreadable"]+=1
                continue
            counts["parsed_pairs"]+=1
            for symbol in sorted(set(earlier)&set(later)):
                f,h=earlier[symbol],later[symbol]
                counts["same_name"]+=1
                if ast.dump(f.args)!=ast.dump(h.args):continue
                counts["same_signature"]+=1
                try:
                    kind=change(f,h)
                    if kind is None:continue
                    counts["one_line"]+=1
                    parent=project_function(old,path,symbol)
                    fresh=project_function(new,path,symbol)
                    if parent.prefix!=fresh.prefix:
                        counts["dependencies_changed"]+=1
                        continue
                    ident=key([name,row["before"],path,row["commit"],symbol])
                    changed[ident]=dict(**row,target=symbol,original=parent.identity,
                       successor=fresh.identity,delta=kind,id=ident)
                except EXCEPTIONS:
                    counts["unsupported"]+=1
            if (i+1)%2000==0:print(name,i+1,len(changed),flush=True)
    found=[changed[t] for t in sorted(changed)[:320]]
    counts.update(commits=len(commits),candidates=len(changed),selected=len(found))
    mark=seal(HERE/name/"pairs.json",found)
    save(DEST/name/"catalogue.json",dict(inventory=mark,version=sha(__file__),filter=dict(counts),
                snapshot=REPOS[name][1],seconds=time.monotonic()-start))
    print(name,counts,mark,flush=True)


def tested_paths(name,ref,path,subject,get,cached):
    if ref not in cached:cached[ref]=files(name,ref)[0]
    fileset=cached[ref]
    selected={}
    for filename,oid in fileset.items():
        relative=filename.split("/")
        if (filename==path or filename.endswith("/__init__.py") or
                "tests"in relative or relative[-1].startswith("test_") or relative[-1].endswith("_test.py")):
            raw=get(oid)
            if filename==path or filename.endswith("/__init__.py")or subject.encode()in raw:
                selected[filename]=raw
    return selected


def owned(name):
    tick=time.monotonic()
    tasks=read(HERE/name/"pairs.json")
    counter=Counter()
    cache={}
    db=[]
    with objects(name)as get:
        for i,t in enumerate(tasks):
            facts={}
            for tag,ref,oid in [("prior",t["parent"],t["before"]),("later",t["commit"],t["after"])]:
                subset=tested_paths(name,ref,t["path"],t["target"],get,cache)
                subject=key([t["path"],t["target"]])
                require(t["path"] in subset and subset[t["path"]]==get(oid),"Wrong file")
                project=Project.from_text(name,subset)
                data=Collection(project)
                job=data.contracts.get(subject)
                if job:
                    counter[tag]+=1
                    facts[tag]=dict(calls=job.examples,origins=job.origins,program=job.unit.identity)
                else:
                    facts[tag]=None
            if facts["prior"]or facts["later"]:
                db.append(dict(**t,**facts))
            if (i+1)%40==0:print(name,"examples",i+1,len(db),flush=True)
    record=seal(HERE/name/"owners.json",db)
    counts=dict(counter,selected=len(tasks),owned=len(db),revisions=len(cache))
    save(DEST/name/"owners.json",dict(fields=counts,scope=record,worker=sha(__file__),seconds=time.monotonic()-tick))
    print(name,counts,flush=True)


if __name__=="__main__":
    {"catalogue":catalogue,"owned":owned}[sys.argv[1]](sys.argv[2])
