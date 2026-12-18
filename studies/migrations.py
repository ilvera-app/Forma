"""Prepare versioned tasks where a user has demonstrated a change in one file."""
from __future__ import annotations

from pathlib import Path
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
import json
import re
import sys
import time
import textwrap

from forma.paths import STATE,HOME,read,sha,key,require,seal,save,atomic,digest,canonical
from forma.project import sensible,relpath,SKIP
from .archive import cases
from .revisions import git,objects,GITID,OUTPUT,SPLIT

SUITE=OUTPUT/"analogies"
FOREIGN={
 "axios":"js","babel":"js","preact":"js","core":"ts","docusaurus":"ts",
 "gson":"java","lombok":"java","lucene":"java","javaparser":"java","druid":"java",
 "axum":"rs","ruff":"rs","ripgrep":"rs","coreutils":"rs","tokio":"rs","nushell":"rs",
 "gin":"go","caddy":"go","hugo":"go","prometheus":"go",
 "redis":"c","jq":"c","rubocop":"rb","jekyll":"rb","fluentd":"rb",
 "framework":"php","carbon":"php","phpspreadsheet":"php","fmt":"h","json":"hpp"}
exclude=re.compile(r"(^|[/_.-])(tests?|specs?|examples?|docs?|scripts?|benchmarks?|snapshots?|fixtures?|"
                   r"generated|vendors?|vendored|packages-lock|third[_-]?party|node_modules|deps|dist|build|"
                   r"__tests__|__fixtures__|external|dependencies|samples?|demos?|translations|locales?|min)([/_.-]|$)",re.I)


def suitable(path):
    if path.startswith('"') or exclude.search(path) or re.search(r"(Tests?|TestCase|Spec|Benchmark)\.",path):
        return False
    if not all(sensible(s)and s not in SKIP for s in path.split("/")):
        return False
    try:
        relpath(path)
    except ValueError:
        return False
    return True


def count_files(repo,ext):
    gitdata=git(repo,"log","--all","--no-merges","--no-renames","--no-ext-diff","--no-textconv",
            "--format=!%H %P %aI","--raw","--numstat","--no-abbrev","--diff-filter=M",
            "--max-count=1400","--","*."+ext).decode("utf8","replace")
    state=None
    refs={}
    counter=Counter()
    groups=defaultdict(list)
    for line in gitdata.splitlines():
        if line.startswith("!"):
            refs={}
            fields=line[1:].split()
            state=fields if len(fields)==3 else None
        elif line.startswith(":") and state:
            cells=line.split("\t")
            if len(cells)==2:
                p,q,a,b,k=cells[0][1:].split()
                if p.startswith("100")and q.startswith("100"):
                    refs[cells[1]]=a,b
        elif line.startswith("1\t1\t") and state:
            path=line.split("\t",2)[-1]
            counter["one_for_one"]+=1
            if path not in refs or not suitable(path):
                continue
            counter["not_excluded"]+=1
            rev,parent,date=state
            require(bool(re.fullmatch(GITID,rev)and re.fullmatch(GITID,parent)),"Broken history")
            before,after=refs[path]
            groups[rev].append(dict(project=repo,base=parent,file=path,before=before,after=after,rev=rev))
    candidates=[v for v in groups.values()if len(v)>1]
    counter["multi"]=len(candidates)
    return sorted(candidates,key=lambda v:key([repo,v[0]["base"]])),counter


def line_change(entry,read_blob):
    x,y=[read_blob(entry[k],220000) for k in ("before","after")]
    if not x or not y or b"\0"in x or b"\0"in y:
        return
    try:
        before=x.decode().splitlines()
        after=y.decode().splitlines()
    except UnicodeError:
        return
    if len(before)!=len(after):
        return
    indices=[i for i in range(len(before))if before[i]!=after[i]]
    if len(indices)!=1:
        return
    j=indices[0]
    old=before[j].strip()
    new=after[j].strip()
    if (min(len(old),len(new))<4 or old==new or max(len(old),len(new))>220 or
        any(t.startswith(("#","//","/*","* ","<!--","*/"))for t in (old,new))):
        return
    if re.sub(r"\s+","",old)==re.sub(r"\s+","",new):
        return
    uid=key([entry["project"],entry["base"],entry["file"],j+1])
    path=OUTPUT/"source"/(entry["before"]+".py.txt")
    if not path.exists():
        atomic(path,x)
    require(sha(path)==digest(x),"Misidentified source")
    a=dict(uid=uid,project=entry["project"],base=entry["base"],file=entry["file"],before=entry["before"],
           source=sha(path),line=j+1,request="",start=1,end=len(before),symbol=None)
    b=dict(uid=uid,reference=after[j],later=entry["after"],actual=entry["rev"],cluster=key([old,new]))
    return a,b


def bundle(items,ext):
    items=sorted(items,key=lambda ab:key([ab[0]["base"],ab[0]["file"]]))
    a,b=items[0]
    seed=source(a).splitlines()[a["line"]-1]
    public=dict(project=a["project"],base=a["base"],language=ext,observed_file=a["file"],
                revision=a["source"],actor="maintained source",example=dict(old=seed,new=b["reference"],
                line=a["line"]),uid=a["uid"])
    rest=[dict(old=x,later=y)for x,y in items[1:]]
    hidden=dict(uid=a["uid"],targets=rest,commit=b["actual"])
    return public,hidden


def source(r):
    path=OUTPUT/"source"/(r["before"]+".py.txt")
    text=path.read_bytes()
    require(digest(text)==r["source"],"Changed old source")
    return text.decode()


def outside(repo):
    ext=FOREIGN[repo]
    candidates,summary=count_files(repo,ext)
    selected=[]
    with objects(repo)as get:
        for group in candidates:
            if len(selected)>=12:
                break
            summary["examined"]+=1
            rows=[pair for item in group if (pair:=line_change(item,get))]
            if len(rows)>1:
                selected.append(bundle(rows,ext))
    summary.update(accepted=len(selected),targets=sum(len(b["targets"])for a,b in selected))
    return selected,dict(summary)


def write(part,pairs,stats):
    x=[a for a,b in pairs]
    y=[b for a,b in pairs]
    require(len(set(r["uid"]for r in x))==len(x),"Ambiguous demonstration")
    public=seal(SUITE/f"{part}.json",x)
    marked=seal(SUITE/"later"/f"{part}.json",y)
    print(part,len(x),sum(len(b["targets"])for b in y),flush=True)
    seal(SUITE/f"{part}-index.json",dict(data=public,later=marked,stats=stats,sample=sha(__file__),
              design=sha(Path(__file__).with_name("MIGRATIONS.md"))))


def make():
    for part in SPLIT:
        groups=defaultdict(list)
        for a,before,b in cases(part,grader=True):
            groups[b["actual"]].append((a,b))
        pairs=[bundle(values,"py")for values in groups.values()if len(values)>=2]
        write(part,pairs,{"count":len(groups)})
    all_items=[]
    counts={}
    with ThreadPoolExecutor(max_workers=3)as workers:
        for repo,(items,info) in zip(FOREIGN,workers.map(outside,FOREIGN)):
            counts[repo]=info
            print(repo,len(items),info["targets"],flush=True)
            all_items.extend(items)
    write("foreign",all_items,counts)


def data(part,answers=False):
    meta=read(SUITE/f"{part}-index.json")
    path=SUITE/f"{part}.json"
    require(sha(path)==meta["data"],"Changed input")
    if not answers:
        return read(path)
    goals=SUITE/f"later/{part}.json"
    require(sha(goals)==meta["later"],"Wrong labels")
    return read(goals)


if __name__=="__main__":
    make()
