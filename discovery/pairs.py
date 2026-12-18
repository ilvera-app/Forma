"""Data owner. Only base-side content is made available to the predictor."""
from intent_core.sources import *
OLD=STORE
STORE=STATE/"intervention"
OUT=HOME/"results/intervention"
START={HOLD[0]:6,HOLD[1]:7,DEV[0]:4,HOLD[8]:5,HOLD[5]:6,HOLD[14]:5,HOLD[4]:5,HOLD[2]:4}
from collections import Counter
import zlib,ast,hashlib
from studies.horizon_issues import admissible

R=STORE/"public"
J=STORE/"judge"
CLOSE=re.compile(r"\b(?:fix(?:e[sd]|ing)?|clos(?:e[sd]?|ing)|resolv(?:e[sd]?|ing))\s*[:\-]?\s*(?:issues?\s*)?(?:https?://github\.com/[\w.-]+/[\w.-]+/issues/|[\w.-]+/[\w.-]+)?#?(\d+)\b",re.I)
BAD=re.compile(r"(?i)\b(?:redos|denial.of.service|dos attack|phishing|sql.injection|sqli|poisoning|remote.code|xss|rsa|weapon|bioweapon|ransomware|command.injection|exploit\w*|security|malicious|CVE|bypass|untrusted|arbitrary code|catastrophic backtracking)\b")

def relevant(p):
    terms=p.lower().split("/")
    return p.endswith(".py")and not any(x.startswith(("test","doc","bench","example","vendor","tool","script","fixture","build","contrib","typing_test","ci"))for x in terms[:-1])and not terms[-1].startswith(("test","setup.py","conftest","noxfile","conf.py","tasks.py"))


def issue_text(t):return t['title']+"\n"+(t["body"]or "")


def candidates(repo):
    if not directory(repo).exists():return [],{}
    issues={int(t["number"]):t for i in range(START[repo],START[repo]+4)if cache(repo,i).exists()for t in read(cache(repo,i))["issues"]}
    raw=git(repo,["log","--format=%H%x00%P%x00%ct%x00%B%x1e","-n","4500"]).decode("utf8","replace")
    found={}
    stats=Counter(reports=len(issues))
    for record in raw.split("\x1e"):
        if not record.strip():continue
        fields=record.strip().split("\0",3)
        if len(fields)!=4:continue
        commit,parents,seconds,message=fields
        if not parents:continue
        for match in CLOSE.finditer(message):
            ident=int(match[1])
            if ident not in issues:continue
            if "#"not in match[0]and "issues/"not in match[0]:continue
            if "/"in match[0] and repo.lower()not in match[0].lower():continue
            t=issues[ident]
            brief=issue_text(t)
            if int(seconds)<datetime.datetime.fromisoformat(t["created_at"]).timestamp():continue
            if BAD.search(brief+" "+message)or not admissible(brief+" "+message):continue
            if t["state_reason"]=="not_planned":continue
            found.setdefault(ident,[]).append((parents.split()[0],commit,int(seconds)))
    items=[]
    stats["linked"]=len(found)
    for ident,pairs in sorted(found.items()):
        t=issues[ident]
        for base,fixed,sec in sorted(pairs,key=lambda v:v[2]):
            paths=git(repo,["diff","--name-only",base,fixed,"--","*.py"]).decode("utf8","replace").splitlines()
            if not any(relevant(x)for x in paths):continue
            brief=issue_text(t)[:16384]
            items.append(dict(uid=slug(repo)+"-"+str(ident),issue=ident,repo=repo,base=base,brief=brief,
                 fixed=fixed,code_paths=sum(relevant(x)for x in paths),test_change=any("test"in p.lower()for p in paths),
                 has_sample=bool(re.search(r">>>|~~~|\x60{3}|assert |^\s*from \S+ import",brief,re.M))))
            break
    stats["runtime_change"]=len(items)
    stats["marked_samples"]=sum(t["has_sample"]for t in items)
    return items,dict(stats)


def inventory(repo,commit):
    require(re.fullmatch(r"[a-f0-9]{40}",commit),"Bad commit")
    rows={}
    for line in git(repo,["ls-tree","-r","-z",commit]).split(b"\0"):
        if not line:continue
        hdr,path=line.split(b"\t",1)
        mode,kind,oid=hdr.decode().split()
        p=path.decode("utf8","replace")
        if kind=="blob" and mode!="120000"and re.fullmatch(r"[\w./ -]+\.py",p) and ".." not in p.split("/"):
            rows[p]=oid
    return rows


def blobs(repo,oids):
    if not oids:return
    data=git(repo,["cat-file","--batch"],("\n".join(oids)+"\n").encode())
    cursor=0
    for oid in oids:
        last=data.index(b"\n",cursor)
        h,typ,n=data[cursor:last].decode().split()
        require(h==oid and typ=="blob","Bad blob")
        raw=data[last+1:last+1+int(n)]
        cursor=last+2+int(n)
        if len(raw)>1000000 or b"\0"in raw:continue
        try:text=raw.decode("utf-8-sig")
        except UnicodeError:continue
        yield oid,text


def pack(repo,cases):
    for side,folder in (("base",R),("fixed",J)):
        mappings={}
        for t in cases:mappings[t["uid"]]=inventory(repo,t[side])
        objects=set(h for tree in mappings.values()for h in tree.values())
        sources={}
        ids=sorted(objects)
        for i in range(0,len(ids),300):sources.update(blobs(repo,ids[i:i+300]))
        path=folder/(slug(repo)+".z")
        raw=zlib.compress(canonical(dict(maps=mappings,objects=sources)),2)
        if not path.exists():atomic(path,raw)
        require(sha(path)==digest(raw),"Source drift")


def build(tag):
    repos=list(START)
    data=[]
    stats={}
    with concurrent.futures.ThreadPoolExecutor(4)as pool:
        for repo,(cases,info) in zip(repos,pool.map(candidates,repos)):
            if not cases:stats[repo]=info;continue
            stats[repo]=info
            print(repo,info,flush=True)
            exclude=[a for prev in ("dev","holdout")for a in read(OLD/"judge"/(prev+".json"))]
            used={v["fixed"]for v in exclude}
            uids={v["uid"]for v in exclude}
            data+=[c for c in cases if c["fixed"]not in used and c["uid"]not in uids]
    with concurrent.futures.ThreadPoolExecutor(3)as pool:
        futures=[pool.submit(pack,r,[t for t in data if t["repo"]==r])for r in repos if any(t["repo"]==r for t in data)]
        for f in futures:f.result()
    visible=[{k:t[k]for k in ("uid","repo","base","brief","issue")}for t in data]
    seal(R/(tag+".json"),visible)
    seal(J/(tag+".json"),[{k:v for k,v in t.items()if k!="brief"}for t in data])
    seal(OUT/(tag+"-data.json"),dict(source=sha(__file__),stats=stats,n=len(data),public=key(visible),private=sha(J/(tag+".json")),
             stores={r:[sha(folder/(slug(r)+".z"))for folder in (R,J)]for r in {t["repo"]for t in data}}))
    print(tag,len(data),flush=True)


if __name__=="__main__":build(sys.argv[1])
