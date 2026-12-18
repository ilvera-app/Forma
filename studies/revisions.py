"""Read local historical Git objects as inert data. No checkout or executable project code."""
from __future__ import annotations

from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from contextlib import contextmanager
import ast, difflib, hashlib, re, json, os, subprocess, sys
import time, warnings

from forma.paths import HOME,STATE,INTENT,component_name,read,sha,key,save,seal,require,digest
from forma.project import Project,File,EXTENSIONS,SKIP,sensible,relpath,parse_python,CAP
from forma.python_edge import functions

DIRECTORY=INTENT/"grounding/snapshots"
OUTPUT=STATE/"chronicles"
SPLIT=dict(fit=("astropy","sympy","django","matplotlib","sphinx","scikit-learn"),
           development=("xarray","pylint"),transfer=("pytest","requests","flask","seaborn","micropython"))
GITID=r"[0-9a-f]{40}"
TOKEN=re.compile(r"\b\w+\b|[^\w\s]+",re.UNICODE)


def cmd(project):
    path=DIRECTORY/(component_name(project)+".git")
    require(path.is_dir()and not path.is_symlink(),"Missing object store")
    return ["git","--no-pager","--no-optional-locks","--git-dir="+str(path.resolve()),
            "-c","core.fsmonitor=false","-c","log.showSignature=false",
            "-c","diff.external=","-c","core.quotepath=false"]


def git(project,*args):
    return subprocess.check_output(cmd(project)+list(args),timeout=180)


def changes(project,limit,extension="py"):
    # Preserve every first-parent modification under the declared suffix and revision cap.
    data=git(project,"log","--all","--no-merges","--no-renames","--no-ext-diff","--no-textconv",
             "--format=!%H %P %aI","--raw","--no-abbrev","--diff-filter=M",f"--max-count={int(limit)}",
             "--","*."+extension).decode("utf8","replace")
    state=None
    for line in data.splitlines():
        if line.startswith("!"):
            record=line[1:].split()
            if len(record)!=3:
                state=None
                continue
            rev,parent,date=record
            require(re.fullmatch(GITID,rev) and re.fullmatch(GITID,parent),"Invalid metadata")
            state=dict(project=project,rev=rev,parent=parent,date=date)
        elif line.startswith(":") and state:
            cells=line.split("\t")
            if len(cells)!=2:
                continue
            meta,path=cells
            lhs,rhs,a,b,status=meta[1:].split()
            if not (lhs.startswith("100")and rhs.startswith("100")):
                continue
            if any(not sensible(k) or k in SKIP for k in path.split("/")) or path.startswith('"'):
                continue
            yield dict(**state,path=path,before=a,after=b)


@contextmanager
def objects(project):
    """Use a single ordered, validated stream. Never pass a source file to a command."""
    with subprocess.Popen(cmd(project)+["cat-file","--batch"],stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE,bufsize=65536) as process:
        def retrieve(oid,limit=CAP):
            require(bool(re.fullmatch(GITID,oid)),"Invalid git identifier")
            process.stdin.write(oid.encode()+b"\n")
            process.stdin.flush()
            header=process.stdout.readline().strip().split()
            require(len(header)==3 and header[0]==oid.encode(),"Missing local revision")
            size=int(header[2])
            require(0<size<=64*1024**2 or size==0,"Invalid object size")
            raw=process.stdout.read(size)
            require(len(raw)==size and process.stdout.read(1)==b"\n","Broken object")
            actual=hashlib.sha1(header[1]+b" "+header[2]+b"\0"+raw).hexdigest()
            require(actual==oid,"Object failed hash validation")
            return raw if size<=limit else None
        try:
            yield retrieve
        finally:
            process.stdin.close()
            process.wait(timeout=15)


def snapshot(project,revision,cap=120*1024**2):
    require(bool(re.fullmatch(GITID,revision)),"Missing revision")
    entries=git(project,"ls-tree","-rz","--full-tree",revision)
    files={}
    omitted={}
    size=0
    with objects(project)as get:
        for record in entries.split(b"\0"):
            if not record:
                continue
            meta,parts=record.split(b"\t",1)
            mode,t,oid=meta.decode().split()
            path=parts.decode("utf8","replace")
            if t!="blob" or not mode.startswith("100"):
                omitted[path]="not ordinary source"
                continue
            try:
                relpath(path)
            except ValueError:
                omitted[path]="unavailable name"
                continue
            if any(k in SKIP or not sensible(k) for k in path.split("/")) or Path(path).suffix not in EXTENSIONS:
                omitted[path]="excluded"
                continue
            raw=get(oid)
            if raw is None:
                omitted[path]="too large"
                continue
            size+=len(raw)
            require(size<=cap,"Project size limit")
            files[path]=File.create(path,raw)
    return Project(project,files,omitted)


def inspect_project(project,limit=1400):
    start=time.monotonic()
    candidates=list(changes(project,limit))
    records=[]
    pool=set()
    stats=Counter(files=len(candidates))
    def info(body):
        tree=parse_python(body)
        if tree is None:
            return {}
        modules={}
        def add(nodes,pre):
            for node in nodes:
                if isinstance(node,ast.ClassDef):
                    add(node.body,pre+node.name+".")
                elif isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
                    modules[pre+node.name]=node
        add(tree.body,"")
        return modules

    with objects(project)as get:
        for r in candidates:
            path=r["path"].casefold()
            if re.search(r"(^|[/_.-])(tests?|specs?|examples?|docs?|scripts?)([/_.-]|$)",path):
                stats["nonproduct"]+=1
                continue
            fields=[get(r[k],220000)for k in ("before","after")]
            if not all(fields):
                stats["large"]+=1
                continue
            try:
                before,after=[b.decode("utf8") for b in fields]
            except UnicodeError:
                continue
            x,y=before.splitlines(),after.splitlines()
            # Get the isolated aligned region by walking inward. No solution text
            # or location appears in a downstream unassisted task.
            if len(y)!=len(x):
                continue
            touched=[i for i,(l,r0)in enumerate(zip(x,y))if l!=r0]
            stats["same_lines"]+=1
            if len(touched)!=1:
                continue
            index=touched[0]
            old,new=x[index],y[index]
            if (not old or not new or min(len(old),len(new))<4 or max(len(old),len(new))>220 or
                old.strip()==new.strip()or any(s.lstrip().startswith("#")for s in (old,new))):
                continue
            stats["one_line"]+=1
            a,b=info(before),info(after)
            if not a or not b:
                continue
            for name in sorted(a.keys()&b.keys()):
                u,v=a[name],b[name]
                if not u.lineno<=index+1<=u.end_lineno or u.lineno!=v.lineno:
                    continue
                if ast.dump(u)==ast.dump(v):
                    continue
                if ast.get_docstring(u)!=ast.get_docstring(v):
                    continue
                stats["logic"]+=1
                pair=key([ast.dump(u),ast.dump(v)])
                if pair in pool:
                    continue
                pool.add(pair)
                def simple(text,t):
                    if "."in name or not isinstance(t,ast.FunctionDef):
                        return False
                    code="\n".join(text[t.lineno-1:t.end_lineno])
                    return any(f.term is not None for f in functions(code))
                source_ok=simple(x,u)
                target_ok=simple(y,v)
                seen=set(TOKEN.findall(before))
                only=sorted(set(TOKEN.findall(new))-seen)
                stats["pure"]+=int(target_ok)
                stats["known_tokens"]+=int(not only)
                records.append(dict(**r,id=pair,name=name,line=index+1,start=u.lineno,end=u.end_lineno,
                             source_simple=source_ok,target_simple=target_ok,new_tokens=len(only)))
    result=dict(project=project,source=key(candidates),stats=dict(stats),changes=records,cap=limit)
    save(OUTPUT/f"{project}.json",result)
    print(project,stats["files"],len(records),stats["pure"],stats["known_tokens"],round(time.monotonic()-start,1),flush=True)


if __name__=="__main__":
    from pathlib import Path
    with ThreadPoolExecutor(max_workers=3)as workers:
        list(workers.map(inspect_project,[k for names in SPLIT.values()for k in names]))
