"""Post hoc baseline. Shared input reader, no learned ranking, no analogies or derived relations."""
from intent_core.trial import *
from intent_core.guest import validate
from intent_core.readout import clean,repository,events,ERROR
from intent_core.agent import observe
from concurrent.futures import ProcessPoolExecutor

FOLDER=STORE/"traces"
RECORD=OUT/"traces"


def replay(indices):
    warnings.simplefilter("ignore")
    d,p=corpus("holdout")
    for i in indices:
        r=d[i]
        path=FOLDER/"pred"/f"{i:04}.json"
        if path.exists():continue
        txt=clean(r["brief"])
        report=dict(uid=r["uid"],chosen=None,status="hold")
        errors=set(ERROR.findall(txt))
        if errors or "assert "in txt:
            files=tree(r,STORE/"public",p["stores"][r["repo"]][0])
            ix=repository(files)
            probes=[]
            for e in events(txt,ix):
                try:validate(e.setup,e.expr,ix[0])
                except Exception:continue
                if e.is_assert:probes.append(make(e.setup,e.expr,"predicate",True,e.index,0,"given assertion"))
                if errors:probes.append(make(e.setup,e.expr,"completes","*",e.index,0,"given exception"))
            probes=probes[:36]
            if probes:
                answers,state=observe(files,probes)
                for q,v in zip(probes,answers):
                    if v and judge(q,v)=="fail"and (q["op"]!="completes"or v.get("error")in errors):
                        if q["op"]=="completes":q["want"]=v["error"]
                        report.update(chosen=q,status="submitted")
                        break
        seal(path,report)


def grade(indices):
    d,p=corpus("holdout")
    hashes=read(RECORD/"lock.json")
    for i in indices:
        r=d[i]
        f=FOLDER/"pred"/f"{i:04}.json"
        require(sha(f)==hashes[str(i)],"Different submission")
        q=read(f)["chosen"]
        if q is None:continue
        out=FOLDER/"grades"/f.name
        if out.exists():continue
        old,new=[tree(r,STORE/side,p["stores"][r["repo"]][j])for j,side in enumerate(("public","judge"))]
        changed={k for k in set(old)|set(new)if old.get(k)!=new.get(k)}
        passed=True
        records=[]
        for files,label in [(old,"fail"),(new,"pass")]:
            results=[]
            for _ in range(2):
                answers,status=observe(files,[q])
                v=answers[0]or {}
                results.append(dict(outcome=judge(q,v),digest=deterministic(v),touch=bool(changed&{k for k,n in v.get("hit",[])})))
            passed=passed and results[0]==results[1]and results[0]["touch"]and results[0]["outcome"]==label
            records.append(results)
        seal(out,dict(uid=r["uid"],reproduced=passed,records=records))


if __name__=="__main__":
    d,p=corpus("holdout")
    indices=list(range(len(d)))
    random.Random(735).shuffle(indices)
    chunks=[indices[j::WORKERS]for j in range(WORKERS)]
    with ProcessPoolExecutor(max_workers=WORKERS)as pool:
        list(pool.map(replay,chunks))
        seal(RECORD/"lock.json",{str(i):sha(FOLDER/"pred"/f"{i:04}.json")for i in indices})
        print("locked",flush=True)
        list(pool.map(grade,chunks))
    result=[read(f)for f in sorted((FOLDER/"grades").glob("*.json"))]
    solved=[v["uid"]for v in result if v["reproduced"]]
    seal(RECORD/"control.json",dict(posthoc=True,n=len(d),submitted=len(result),solved=solved,source=sha(__file__),lock=sha(RECORD/"lock.json")))
    print(len(result),solved)
