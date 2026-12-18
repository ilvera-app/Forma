"""Audit provenance and replay invariants without fitting any state."""
from .carry_data import OUT,LOCAL,PREV,EARLY,REPO,path
from forma import carry,continuum,concepts as c
from forma.paths import *
from collections import Counter
import platform

def audit():
    prior={tuple(v["source"])for v in read(EARLY/"verification.json").values()}
    trained={key(q)for t in read(PREV/"fit.json").values()for q in t}
    summary={};seen=set()
    for tag in ("new","sparse","replay"):
        folder,out=(LOCAL,OUT)if tag=="new"else(LOCAL/tag,OUT/tag)
        pin=read(out/"split.json")
        require(sha(folder/"later.json")==pin["hidden"],"Changed target")
        cases=read(folder/"later.json")
        if tag!="replay":
            proof=read(out/"protocol.json")
            require(proof["archive"]==sha(path(REPO))and proof["fit"]==sha(PREV/"fit.json"),"Changed archive")
            require(proof["jobs"]==sha(folder/"owner.json")and proof["contract"]==sha(HOME/("studies/CARRY.md"if tag=="new"else "studies/CARRY_PARTIAL.md")),"Changed policy")
            for part in range(4):require(read(out/f"owner-{part}.json")["observations"]==sha(folder/f"calls-{part}.json"),"Changed observations")
        record={};rounds={};pids=set()
        for n in (2,4,8):
            f=folder/f"visible-{n}.json"
            require(sha(f)==pin["shown"][str(n)],"Different evidence")
            record[n]=read(f)
            if tag=="sparse":
                meta=read(out/f"frontier-{n}.json");f=folder/f"frontier-{n}.json"
                require(meta["states"]==sha(f)and meta["engine"]==continuum.stamp(),"Changed frontier")
            else:
                meta=read(out/f"freeze-{n}.json");f=folder/f"states-{n}.json"
                require(meta["choices"]==sha(f)and meta["stamp"]==carry.version(),"Different decision")
                pids.add(meta["pid"])
            rounds[n]=read(f);require(set(cases)==set(record[n])==set(rounds[n]),"Missing subject")
        if tag!="sparse":
            require(len(pids)==3,"Same process")
            require(sha(out/"ledger.json")==read(out/"scores.json")["ledger"],"Changed ledger")
        checks=Counter()
        for k,r in cases.items():
            rows=record[8][k]+r["rows"]
            if tag!="replay":
                owner=tuple(r["source"])
                require(owner not in seen and owner not in prior,"Repeated subject")
                seen.add(owner)
                require(not trained.intersection(map(key,rows)),"Training overlap")
            require(len(set(key(x)for x,y in rows))==len(rows),"Repeated call")
            checks["held"]+=len(r["rows"]);checks["subjects"]+=1
            for n in (2,4,8):
                prefix=record[n][k]
                require(rows[:n]==prefix,"Evidence drift")
                cards=rounds[n][k]
                if n==2:require(len({v["proposal"]for v in cards.values()if isinstance(v,dict)})==1,"Unequal start")
                for arm,v in cards.items():
                    if not isinstance(v,dict):continue
                    s=v["state"]
                    require(s["evidence"]==key(prefix)and s["scope"]==k and s["observed"]==n,"Scope")
                    want=key(rounds[n//2][k][arm]["state"])if n>2 and arm!="scratch"else None
                    require(s["parent"]==want,"Wrong parent")
                    require((v["attempts"]if tag=="sparse"else v["stats"]["cost"])<=4000,"Cost")
                    require(not set(key(t)for t in s["live"])&{r["term"]for r in s["refuted"]},"Refuted program revived")
                    for entry in s["refuted"]:
                        require(key(prefix[entry["index"]])==entry["observation"],"Detached counterexample")
                    checks["decisions"]+=1
        summary[tag]=checks
    print(summary,seal(OUT/"audit.json",dict(script=sha(__file__),checks=summary,release=False)))
    files=[*HOME.glob("forma/carry*.py"),HOME/"forma/continuum.py",*HOME.glob("studies/carry*.py"),
           *HOME.glob("studies/CARRY*.md"),*OUT.rglob("*.json"),*LOCAL.glob("*.json"),*LOCAL.glob("sparse/*.json"),
           *LOCAL.glob("replay/*.json"),HOME/"results/induce/selector.json"]
    for f in files:
        if f.suffix==".py":compile(f.read_bytes(),str(f),"exec")
    hashes={p.relative_to(HOME).as_posix():sha(p)for p in files if p!=OUT/"manifest.json"}
    print(len(hashes),seal(OUT/"manifest.json",dict(files=hashes,python=platform.python_version())))
if __name__=="__main__":audit()
