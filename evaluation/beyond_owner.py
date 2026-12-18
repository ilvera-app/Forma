"""General v2. Issue text + parent tree, no reproducer or target file supplied."""
from .general2_tree import *
from discovery.pairs import BAD,relevant
from studies.horizon_issues import admissible
import datetime,zlib,random
from collections import Counter
def stamp(s):return int(datetime.datetime.fromisoformat(s).timestamp())
def collect(repo):
    tickets={}
    for f in [f for sub in ("beyond",)for f in (P/sub).glob(pin(repo)+"-*.json")]:
        for t in read(f)["issues"]:tickets[t["number"]]=t
    old={e[0]for e in read(HOME/"results/growth-v1/harvest.json")["jobs"]}
    previous=read(P/"owner.json")+read(P/"extra-owner.json")+read(P/"reserve-owner.json")+read(P/"inquest-owner.json")
    old.update(v["fixed"]for v in previous)
    raw=git(repo,["log","--format=%H%x00%P%x00%ct%x00%B%x1e"]).decode("utf8","replace")
    found={}
    used=set()
    for block in reversed(raw.split("\x1e")):
        fields=block.strip().split("\0",3)
        if len(fields)!=4:continue
        commit,parents,t,msg=fields
        if not parents or commit in old or not re.search(r"(?i)\b(fix\w*|clos\w*|resolv\w*|bug|issue|correct\w*|handle\w*|avoid\w*|prevent\w*)\b",msg):continue
        ids=[int(n) for n in re.findall(r"(?:#|/issues/)(\d+)",msg)]
        for n in ids:
            if n not in tickets or n in found or commit in used:continue
            q=tickets[n]
            if stamp(q["created_at"])>int(t):continue
            brief=q["title"]+"\n"+(q["body"]or "")
            if BAD.search(brief+msg)or not admissible(brief+msg)or len(brief)>24000:continue
            if re.search(r"(?im)^(?:diff --git|@@ |[+]{3} b/)|\b(?:patch|workaround|suggested fix|proposed fix|solution|i fixed|my fix)\b",brief):continue
            base=parents.split()[0]
            paths=git(repo,["diff","--name-only",base,commit,"--","*.py"]).decode(errors="replace").splitlines()
            if not any(relevant(k)for k in paths):continue
            if any(v["base"]==base or v["uid"]==f"{repo}#{n}"or v["brief"]==brief for v in previous):continue
            found[n]=dict(repo=repo,number=n,uid=f"{repo}#{n}",brief=brief,base=base,fixed=commit,when=int(t),
                          edited=stamp(q["updated_at"])>int(t))
            used.add(commit)
    rows=sorted(found.values(),key=lambda x:x["when"],reverse=True)[:10]
    for r in rows:
        path=P/"parents"/(pin(repo)+"-"+r["base"]+".bin")
        if not path.exists():atomic(path,zlib.compress(canonical(snapshot(repo,r["base"])),3))
        r["digest"]=sha(path)
    print(repo,len(rows),flush=True)
    return rows
if __name__=="__main__":
    with concurrent.futures.ThreadPoolExecutor(4)as pool:rows=sum(pool.map(collect,REPOS),[])
    random.Random(66603).shuffle(rows)
    public=[{k:v for k,v in r.items()if k not in ["fixed","when","edited"]}for r in rows]
    require(rows and len(set(t["uid"]for t in rows))==len(rows),"issues")
    seal(P/"beyond-public.json",public)
    seal(P/"beyond-owner.json",rows)
    seal(D/"beyond-cases.json",dict(owner=sha(__file__),public=key(public),private=key(rows),repos=Counter(r["repo"]for r in rows),
         n=len(rows),later_updates=sum(r["edited"]for r in rows),new=sum(r["repo"]in NEW for r in rows),
         v2="One issue and parent project. Denominator all. Strict requires repeatable public failure confirmed on later revision, one patch, preserved controls, independent new regression assertion on changed code. Diagnostic differential evidence reported separately."))
    print(len(rows))
