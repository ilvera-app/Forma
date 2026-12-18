"""Strict before/after reproduction: owner controls the fixed snapshot, labels never return to selection."""
from .sources import *
from .project import corpus,tree
from .algebra import *
from .guest import run,INTERPRETER_SHA
from collections import Counter,defaultdict
import warnings,concurrent.futures,datetime,random

WORKERS=6
ARMS=("literal","assertion","first","structural","combined")
PRIMARY="combined"
HERE=HOME/"intent_core"


def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()


def pins():
    paths=list(HERE.glob("*.py"))+[HOME/"forma/targets.py",HOME/"forma/intent.py",HOME/"forma/contracts.py",
             HOME/"forma/paths.py",STORE/"prior.json",OUT/"dev-data.json",OUT/"holdout-data.json"]
    return {f.relative_to(HOME).as_posix():sha(f)for f in paths}


def protocol():
    rows,p=corpus("holdout")
    d,_=corpus("dev")
    require(not {t["repo"]for t in rows}&{t["repo"]for t in d},"Development overlap")
    require(not {key(t["brief"])for t in rows}&{key(t["brief"])for t in d},"Duplicate text")
    require(not set(v.lower()for v in read(STORE/"prior.json")["repos"])&set(t["repo"].lower()for t in rows),"Training overlap")
    seal(OUT/"protocol.json",dict(utc=utc(),pins=pins(),n=len(rows),dataset=key(p),runtime=INTERPRETER_SHA,arms=ARMS,
        primary=PRIMARY,workers=WORKERS,attempts=1,replays=2,
        gate="Base failure twice. Developer pass twice. Identical required observations within each side. Runtime path must intersect a changed file. No setup errors.",
        limits="Original repository Python code in an isolated guest. External dependencies unavailable. No claim of full application execution.",
        exclude="Negative-only constraints are diagnostic. Separate crash assertions from positive expectations.",
        treatment="Never revise a submitted test after observing the patch or outcomes. Include all preselected issue pairs and all holds."))
    print("locked",len(rows),flush=True)


def owner(tag,folder):
    rows,pin=corpus(tag)
    dest=STORE/folder
    report=OUT/folder
    start=time.perf_counter()
    if tag=="holdout":
        frozen=read(OUT/"protocol.json")
        require(frozen["pins"]==pins()and frozen["dataset"]==key(pin),"Study changed")
    build=key(pins())
    perm=list(range(len(rows)))
    random.Random(33159).shuffle(perm)
    def predict(indices):
        with subprocess.Popen([sys.executable,"-B","-u","-m","intent_core.agent"],
                stdin=subprocess.PIPE,stdout=subprocess.PIPE)as worker:
            for i in indices:
                path=dest/"pred"/f"{i:04}.json"
                if path.exists():continue
                r=rows[i]
                files=tree(r,STORE/"public",pin["stores"][r["repo"]][0])
                packet=canonical(dict(brief=r["brief"],files=files))
                worker.stdin.write(packet+b"\n")
                worker.stdin.flush()
                line=worker.stdout.readline()
                require(line,"Predictor died")
                res=json.loads(line)
                seal(path,dict(uid=r["uid"],request=key(r),packet=digest(packet),build=build,result=res))
            worker.stdin.close()
        require(worker.returncode==0,"Failed predictor")
    with concurrent.futures.ThreadPoolExecutor(WORKERS)as pool:
        list(pool.map(predict,[perm[j::WORKERS]for j in range(WORKERS)]))
    signatures={}
    for i,r in enumerate(rows):
        f=dest/"pred"/f"{i:04}.json"
        doc=read(f)
        require(doc["uid"]==r["uid"]and doc["request"]==key(r)and doc["build"]==build,"Mismatched request")
        signatures[str(i)]=sha(f)
    freeze=report/"answers.json"
    if not freeze.exists():
        seal(freeze,dict(utc=utc(),signatures=signatures,build=build,seconds=time.perf_counter()-start))
    require(signatures==read(freeze)["signatures"],"Changed response")
    print("answers locked",len(signatures),flush=True)


def grade_one(job):
    tag,folder,indices=job
    warnings.simplefilter("ignore")
    rows,pin=corpus(tag)
    dest=STORE/folder
    report=OUT/folder
    frozen=read(report/"answers.json")
    require(frozen["build"]==key(pins()),"Build changed")
    require(pin["private"]==sha(STORE/"judge"/(tag+".json")),"Reference drift")
    refs=read(STORE/"judge"/(tag+".json"))
    for i in indices:
        f=dest/"pred"/f"{i:04}.json"
        target=dest/"replay"/f"{i:04}.json"
        if target.exists():continue
        require(frozen["signatures"][str(i)]==sha(f),"Proposal changed")
        job=read(f)
        r=rows[i]
        require(r["uid"]==refs[i]["uid"]==job["uid"],"Mixed revisions")
        result=job["result"]
        selected=result.get("selected",{})
        plans=decode(base64.b64decode(result["graph"]))if "graph"in result else []
        ids=sorted({i for i in selected.values()if i is not None})
        tests={}
        if ids:
            before,after=[tree(r,STORE/d,pin["stores"][r["repo"]][j])for j,d in enumerate(("public","judge"))]
            changed={name for name in set(before)|set(after)if before.get(name)!=after.get(name)}
            for idx in ids:
                plan=plans[idx]
                runs=[]
                for files in (before,after):
                    obs=[]
                    for _ in range(2):
                        try:
                            answers,status=run(files,[plan])
                            out=answers[0]if answers else {}
                            obs.append(dict(outcome=out,verdict=judge(plan,out),status=status))
                        except Exception as e:
                            obs.append(dict(outcome={},verdict="unknown",status="failure "+type(e).__name__))
                    runs.append(obs)
                stable=all(deterministic(s[0]["outcome"])==deterministic(s[1]["outcome"])for s in runs)
                touch=[sorted(changed&{p for p,n in obs[0]["outcome"].get("hit",[])}) for obs in runs]
                diff=all(t["verdict"]=="fail"for t in runs[0])and all(t["verdict"]=="pass"for t in runs[1])
                state=("unstable" if not stable else "unverified"if any(t["verdict"]=="unknown"for s in runs for t in s)else
                        "not_reproduced"if runs[0][0]["verdict"]!="fail"else "still_failing" if not diff else
                        "unlinked" if not all(touch)else "negative_only"if plan["op"]=="exclude"else "reproduced")
                tests[str(idx)]=dict(plan=plan,state=state,kind=plan["op"],runs=runs,stable=stable,changed=touch)
        seal(target,dict(uid=r["uid"],proposal=sha(f),tests=tests,reference=refs[i]["fixed"]))


def grade(tag,folder):
    from concurrent.futures import ProcessPoolExecutor
    start=time.perf_counter()
    rows,pin=corpus(tag)
    perm=list(range(len(rows)))
    random.Random(39178).shuffle(perm)
    with ProcessPoolExecutor(max_workers=WORKERS)as pool:
        list(pool.map(grade_one,[(tag,folder,perm[j::WORKERS])for j in range(WORKERS)]))
    summary(tag,folder,time.perf_counter()-start)


def summary(tag,folder,elapsed):
    report=OUT/folder
    dest=STORE/folder
    rows,pin=corpus(tag)
    lock=read(report/"answers.json")
    counts=defaultdict(Counter)
    port=Counter()
    evidence=Counter()
    shape=Counter()
    acquisition=Counter()
    totals=Counter()
    stages=defaultdict(Counter)
    ledger=[]
    seen=set()
    for i,r in enumerate(rows):
        f=dest/"pred"/f"{i:04}.json"
        g=dest/"replay"/f"{i:04}.json"
        doc=read(f)
        a=doc["result"]
        b=read(g)
        require(sha(f)==b["proposal"]==lock["signatures"][str(i)],"Corrupt grade")
        audit=a.get("audit",[])
        signals=a.get("selected",{})
        q=dict(i=i,uid=r["uid"],repo=r["repo"],issue=r["issue"],base=r["base"],developer=b["reference"],
               graph=a.get("semantic"),candidates=len(audit),status=a["status"],sha=sha(g),arms={})
        for item in audit:acquisition[item.get("phase","unknown")+"/"+str(item.get("error"))]+=1
        for arm in ARMS:
            j=signals.get(arm)
            state="error"if a["status"]=="worker error"else "hold"
            if j is not None:state=b["tests"][str(j)]["state"]
            q["arms"][arm]=state
            counts[arm][state]+=1
            if arm==PRIMARY:
                stages[r["repo"]][state]+=1
                if j is not None:
                    test=b["tests"][str(j)]
                    q.update(kind=test["kind"],strategy=audit[j]["reason"],chosen=j)
                    if state=="reproduced":
                        shape[test["kind"]]+=1
                        port[audit[j]["reason"]]+=1
                        token=(r["repo"],r["base"],b["reference"])
                        seen.add(token)
        totals["no_hypothesis"]+=int(not audit)
        totals["with_base_observations"]+=int(any(x["verdict"]!="unknown"for x in audit))
        totals["reported_literal"]+=int(bool(a.get("literal")))
        totals["any_submit"]+=int(any(x is not None for x in signals.values()))
        totals["submitted"]+=int(signals.get(PRIMARY)is not None)
        totals["unique_issue_texts"]=len({key(t["brief"])for t in rows})
        if audit:
            for k in ("bytes","n","raw","compressed_json"):evidence[k]+=a[k]
            evidence["reports"]+=1
            evidence["source_bytes"]+=len(r["brief"].encode())
        ledger.append(q)
    totals["unique_reproducing_revision_pairs"]=len(seen)
    data=dict(totals=totals,counts=counts,projects=stages,kinds=shape,reasons=port,evidence=evidence,execution=acquisition,ledger=ledger,
        n=len(rows),utc=utc(),answers=sha(report/"answers.json"),predict_seconds=lock["seconds"],grade_seconds=elapsed)
    seal(report/"scores.json",data)
    print(tag,len(rows),dict(counts),shape,totals,evidence,flush=True)


if __name__=="__main__":
    warnings.simplefilter("ignore")
    cmd=sys.argv[1]
    if cmd=="freeze":protocol()
    else:
        tag,folder=sys.argv[2:4]
        if cmd in ("all","predict"):owner(tag,folder)
        if cmd in ("all","grade"):grade(tag,folder)
