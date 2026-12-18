"""Read existing public SWE-bench metadata and base trees. Never check out or execute repositories."""
from __future__ import annotations
from collections import Counter
import re,sys,subprocess,zlib
from forma.paths import *
from .horizon_sources import ROOT,OUT

BASE=ARCH/"intent/grounding"
LOCAL=ROOT/"issues"
sys.path.insert(0,str(HUMAN/"vendor"))
import pyarrow.parquet as pq

def repository(repo):
    require(re.fullmatch(r"[\w.-]+/[\w.-]+",repo),"Invalid repo")
    return BASE/"snapshots"/(repo.split("/")[-1]+".git")


def git(repo,args,stdin=b""):
    return subprocess.run(["git","-C",str(repository(repo)),*args],input=stdin,check=True,stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,timeout=60).stdout


def inventory(repo,commit):
    require(re.fullmatch("[a-f0-9]{40}",commit),"Bad commit")
    output=git(repo,["ls-tree","-r","-z",commit])
    paths=[]
    for item in output.split(b"\0"):
        if not item:continue
        info,raw=item.split(b"\t",1)
        mode,kind,oid=info.decode().split()
        if kind!="blob" or mode=="120000":continue
        name=raw.decode("utf-8","replace")
        if not name.endswith(".py") or any(p in name.lower().split("/") for p in (".git","venv","vendor")):continue
        if not re.fullmatch(r"[\w. /+-]+",name) or ".." in name.split("/"):continue
        paths.append([name,oid])
    return paths


def bodies(repo,hashes):
    ordered=list(dict.fromkeys(hashes))
    require(all(re.fullmatch("[a-f0-9]{40}",h)for h in ordered),"Bad object ID")
    p=subprocess.Popen(["git","-C",str(repository(repo)),"cat-file","--batch"],stdin=subprocess.PIPE,
              stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    try:
        for i in range(0,len(ordered),64):
            block=ordered[i:i+64]
            p.stdin.write(("\n".join(block)+"\n").encode())
            p.stdin.flush()
            for h in block:
                label,tag,length=p.stdout.readline().decode().strip().split()
                require(label==h and tag=="blob","Unexpected Git object")
                raw=p.stdout.read(int(length))
                require(p.stdout.read(1)==b"\n","Short blob")
                if len(raw)<=512000 and b"\0"not in raw:yield h,raw
    finally:
        p.stdin.close()
        p.stdout.close()
        p.wait(timeout=20)


def reference(patch):
    return [s.strip() for s in re.findall(r"^\+\+\+ b/(.+?)$",patch,re.M)if s.endswith(".py")]


def admissible(text):
    return not re.search(r"\b(?:vulnerabilit\w*|exploit\w*|CVE|XSS|CSRF|malware|weapon\w*|credential\w*|security|passwords?|pickle|injection|authenticat\w*|attack\w*|cryptograph\w*|bypass|path traversal|remote code execution)\b",text,re.I)


def table(name):
    for batch in pq.ParquetFile(BASE/(name+".parquet")).iter_batches(500,columns=["repo","instance_id","base_commit","problem_statement","patch"]):
        yield from batch.to_pylist()


def select():
    old={r["id"]for p in ("focus-grades.json","grades.json")for r in read(BASE/"current"/p)}
    data=list(table("archive"))
    official=set(r["instance_id"]for r in table("test"))
    stats=Counter()
    eligible=[]
    seen=set()
    for repo in sorted({r["repo"]for r in data}):
        rows=[r for r in data if r["repo"]==repo]
        commits=[r["base_commit"]for r in rows]
        flags=git(repo,["cat-file","--batch-check=%(objecttype)"],("\n".join(commits)+"\n").encode()).splitlines()
        for r,flag in zip(rows,flags,strict=True):
            ident=r["instance_id"]
            text=r["problem_statement"]
            if ident in old or ident in official:stats["exposed"]+=1;continue
            if flag!=b"commit":stats["no_local_snapshot"]+=1;continue
            if not admissible(text):stats["scope"]+=1;continue
            if key(text)in seen:stats["duplicate"]+=1;continue
            seen.add(key(text))
            eligible.append(dict(repo=repo,id=ident,commit=r["base_commit"],brief=text[:32768]))
    LOCAL.mkdir(exist_ok=True,parents=True)
    seal(LOCAL/"requests.json",eligible)
    seal(OUT/"requests.json",dict(source=sha(__file__),n=len(eligible),repos=Counter(r["repo"]for r in eligible),
        original=len(data),exclusions=stats,archive=sha(BASE/"archive.parquet"),request_hash=key(eligible)))
    print(len(eligible),stats)


def acquire(j):
    rows=read(LOCAL/"requests.json")
    repos=sorted({r["repo"]for r in rows})
    for i,repo in enumerate(repos):
        if i%3!=j:continue
        doc={}
        for r in rows:
            if r["repo"]!=repo:continue
            doc[r["id"]]=inventory(repo,r["commit"])
        path=LOCAL/(repo.split("/")[-1]+".z")
        raw=zlib.compress(canonical(doc),3)
        if path.exists():require(sha(path)==digest(raw),"Changed base tree")
        else:atomic(path,raw)
        seal(path.with_suffix(".tree.json"),dict(repo=repo,sha=sha(path),cases=len(doc),
             objects=len({h for pairs in doc.values()for _,h in pairs})))
        print(repo,len(doc),flush=True)


def fit():
    tasks=[]
    seen=set()
    held=list(table("archive"))
    block={r["repo"]for r in held}
    reserved={key(r[k])for r in held for k in ("problem_statement","patch")}
    for r in table("train"):
        if r["repo"] in block or key(r["problem_statement"])in reserved or key(r["patch"])in reserved:continue
        if not admissible(r["problem_statement"]) or key(r["problem_statement"])in seen:continue
        names=reference(r["patch"])
        if not names or len(names)>10:continue
        seen.add(key(r["problem_statement"]))
        tasks.append(dict(id=r["instance_id"],repo=r["repo"],brief=r["problem_statement"][:8192],paths=names))
    seal(LOCAL/"learning.json",tasks)
    print("fit",len(tasks),len({r["repo"]for r in tasks}))


if __name__=="__main__":
    cmd=sys.argv[1]
    if cmd=="select":select()
    elif cmd=="fit":fit()
    else:acquire(int(cmd))
