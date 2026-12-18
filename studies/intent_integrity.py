"""Final independent integrity check for main and supplemental intent studies."""
from intent_core.trial import *
from intent_core.pairs import CLOSE,cache
from intent_core.audit import audit


def main():
    audit()
    rows,p=corpus("holdout")
    ref=read(STORE/"judge/holdout.json")
    require(sha(STORE/"judge/holdout.json")==p["private"],"Revisions changed")
    by_repo=defaultdict(list)
    for i,r in enumerate(rows):
        by_repo[r["repo"]].append(i)
    for repo,indices in by_repo.items():
        reports={v["number"]:v for n in range(1,7)if cache(repo,n).exists()for v in read(cache(repo,n))["issues"]}
        commits=git(repo,["log","--format=%H%x00%P%x00%B%x1e","-n","4500"]).decode("utf-8","replace")
        structure={}
        for chunk in commits.split("\x1e"):
            if not chunk.strip():continue
            k,parents,body=chunk.strip().split("\0",2)
            structure[k]=(parents.split(),{int(m[1])for m in CLOSE.finditer(body)})
        for i in indices:
            r=rows[i]
            original=reports[r["issue"]]
            require((original["title"]+"\n"+(original["body"]or ""))[:16384]==r["brief"],"Issuer mismatch")
            parents,ids=structure[ref[i]["fixed"]]
            require(r["issue"]in ids and parents[0]==r["base"]and r["uid"]==ref[i]["uid"],"Bad commit linkage")
    primary=OUT/"holdout"
    baseline=read(OUT/"traces/control.json")
    require(sha(HOME/"studies/trace_control.py")==baseline["source"],"Changed trace runner")
    v=read(OUT/"extension/protocol.json")
    require(sha(HOME/"studies/intent_probes.py")==v["source"],"Changed supplemental runner")
    score=read(primary/"scores.json")
    confirm=Counter()
    for i,r in enumerate(rows):
        name=f"{i:04}.json"
        source=read(STORE/"holdout/pred"/name)
        require(key(r)==source["request"],"Different public data")
        for group,record in [("traces",read(OUT/"traces/lock.json")),("extension",read(OUT/"extension/answers.json")["stamps"]),
                             ("repeat",read(OUT/"repeat/answers.json")["signatures"])]:
            require(sha(STORE/group/"pred"/name)==record[str(i)],"Probe edited")
        first=source["result"]
        second=read(STORE/"repeat/pred"/name)["result"]
        for k in ("graph","semantic","selected","actual","audit"):
            require(first[k]==second[k],"Repeat changed")
        if first["n"]:confirm["nonempty"]+=1
        if score["ledger"][i]["arms"]["combined"]=="reproduced":confirm["reproduced"]+=1
        confirm["cases"]+=1
    for report in ("README.md","METHOD.md","holdout/cases.md","repeated/cases.md"):
        path=OUT/report
        for href in re.findall(r"\]\(([^)]+)\)",path.read_text(encoding="utf-8")):
            if not href.startswith("https://"):require((path.parent/href).exists(),"Broken "+href)
    seal(OUT/"integrity.json",dict(source=sha(__file__),primary=sha(primary/"audit.json"),counts=confirm,
          reports={k:sha(OUT/k)for k in ["README.md","METHOD.md","holdout/cases.md","traces/control.json","extension/results.json","holdout-review.json","holdout/salience.json"]}))
    print("verified",confirm)


if __name__=="__main__":main()
