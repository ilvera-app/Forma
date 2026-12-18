"""Data owner. Exposes only issue text and parent-side Python to the worker."""
from .field_issues import *
from discovery.pairs import BAD,relevant
from studies.horizon_issues import admissible
import datetime,zlib,hashlib
from collections import Counter

def pin(repo):return repo.replace("/","_")
def stamp(t):return int(datetime.datetime.fromisoformat(t).timestamp())
def tree(repo,commit):
    require(re.fullmatch("[a-f0-9]{40}",commit),"bad revision")
    paths={}
    for line in git(repo,["ls-tree","-r","-z",commit]).split(b"\0"):
        if not line:continue
        info,p=line.split(b"\t",1)
        mode,typ,h=info.decode().split()
        name=p.decode("utf8","replace")
        if typ=="blob" and mode!="120000"and re.fullmatch(r"[\w./ -]+\.py",name)and ".."not in name.split("/"):
            paths[name]=h
    return paths
def bodies(repo,oids):
    if not oids:return
    payload=git(repo,["cat-file","--batch"],("\n".join(oids)+"\n").encode())
    i=0
    for oid in oids:
        j=payload.index(b"\n",i)
        h,typ,n=payload[i:j].decode().split()
        require(h==oid and typ=="blob","bad object")
        v=payload[j+1:j+1+int(n)]
        i=j+2+int(n)
        if len(v)>1250000 or b"\0"in v:continue
        try:yield oid,v.decode("utf-8-sig")
        except UnicodeError:continue

def snapshot(repo,commit):
    paths=tree(repo,commit)
    objs=dict(bodies(repo,sorted(set(paths.values()))))
    return {p:objs[h]for p,h in paths.items()if h in objs}

def cases(repo):
    if not folder(repo).exists():return []
    tickets={q["number"]:q for i in [1,2,3]if cache(repo,i).exists()for q in read(cache(repo,i))["issues"]}
    raw=git(repo,["log","--format=%H%x00%P%x00%ct%x00%B%x1e"]).decode("utf8","replace")
    found={}
    for row in reversed(raw.split("\x1e")):
        fields=row.strip().split("\0",3)
        if len(fields)!=4:continue
        commit,parents,when,msg=fields
        if not parents:continue
        ids=[int(x)for x in re.findall(r"(?:#|/issues/)(\d+)",msg)]
        for ident in ids:
            if ident not in tickets or ident in found:continue
            q=tickets[ident]
            brief=q["title"]+"\n"+(q["body"]or "")
            if stamp(q["created_at"])>int(when):continue
            if BAD.search(brief+msg) or not admissible(brief+msg)or len(brief)>24000:continue
            if re.search(r"(?im)^(?:diff --git|@@ |[+]{3} b/)|\b(?:patch|workaround|suggested fix|proposed fix|solution)\b",brief):continue
            parent=parents.split()[0]
            paths=git(repo,["diff","--name-only",parent,commit,"--","*.py"]).decode(errors="replace").splitlines()
            if not any(relevant(p)for p in paths):continue
            if not re.search(r"(?i)\b(?:fix\w*|clos\w*|resolv\w*|bug|issue|correct\w*|support\w*|add\w*)\b",msg):continue
            found[ident]=dict(uid=f"{repo}#{ident}",repo=repo,number=ident,brief=brief,base=parent,
                fixed=commit,when=int(when),edited=stamp(q["updated_at"])>int(when))
    unique={}
    for c in found.values():unique.setdefault(c["fixed"],c)
    return list(unique.values())

def prepare(repo):
    rows=cases(repo)
    print(repo,len(rows),flush=True)
    for row in rows:
        path=BASE/"public"/pin(repo)/(row["base"]+".bin")
        if not path.exists():atomic(path,zlib.compress(canonical(snapshot(repo,row["base"])),2))
        row["digest"]=sha(path)
    return rows

if __name__=="__main__":
    with concurrent.futures.ThreadPoolExecutor(5)as pool:rows=sum(pool.map(prepare,REPOS),[])
    rows.sort(key=lambda t:(t["when"],t["uid"]))
    public=[{k:v for k,v in t.items()if k not in ("fixed","when","edited")}for t in rows]
    seal(BASE/"public/issues.json",public)
    seal(BASE/"judge/issues.json",rows)
    seal(OUT/"data.json",dict(files=sha(__file__),public=key(public),private=key(rows),repos=Counter(r["repo"]for r in rows)))
    print("prepared",len(rows))
