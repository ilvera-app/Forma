"""Independent score of sealed versions on the preassigned invocation set."""
from __future__ import annotations

import ast
from collections import Counter
import itertools,math
from pathlib import Path
import sys,time

import numpy as np
from .fix_inputs import REPORT,PROTOCOL,BASE,POOL,scan,EXPECTED,ARCHIVE
from .fix_search import JOBS,support,version,exposure
from forma import assay,lab
from forma.concepts import same
from forma.paths import read,key,digest,require,sha,seal,atomic,canonical,save


def open_held():
    lock=read(REPORT/"sealed.json")
    require(version()==lock["profile"] and len(lock["files"])==138,"Decisions missing")
    docs=read(POOL/"manifest.json")
    later=POOL/"reserved"/"later.json"
    require(sha(later)==docs["files"]["later"]and sha(ARCHIVE)==EXPECTED,"Changed outcomes")
    tasks,questions=exposure()
    for row in tasks:require(sha(BASE/"proposals"/(str(row["index"])+".json"))==lock["files"][row["id"]],
                             "Proposal changed")
    reference=scan(["task_id","declaration","canonical_solution","entry_point"])
    require(len(reference)==164,"Absent controls")
    solutions={int(t["task_id"].split("/")[-1]):t for t in reference}
    pin=key([sha(__file__),sha(REPORT/"sealed.json"),sha(later),EXPECTED])
    return tasks,questions,read(later),solutions,pin


def perform(programs,name,calls):
    """Retry a failed batch separately, keeping all unresolved calls visible."""
    if not programs:return {}
    ids=list(programs)
    try:
        replies,_=lab.execute([programs[j]for j in ids],name,calls,mode="exact",size=5)
    except (ValueError,TypeError,SyntaxError,RecursionError,OverflowError):
        replies=[None]*len(ids)
    answer={}
    for j,batch in zip(ids,replies,strict=True):
        if not batch or not batch.results:
            if len(ids)>1:
                answer.update(perform({j:programs[j]},name,calls))
            elif len(calls)>12 and (not batch or batch.origin.get("state")!="rejected"):
                a=len(calls)//2
                left=perform(programs,name,calls[:a])[j]
                right=perform(programs,name,calls[a:])[j]
                answer[j]=dict(outputs=left["outputs"]+right["outputs"],
                               evidence=left["evidence"]+right["evidence"])
            else:
                answer[j]=dict(outputs=[None]*len(calls),evidence=[None if not batch else batch.origin])
        else:
            require(batch.source==digest(programs[j].encode()) and batch.calls==calls,"Source detached")
            answer[j]=dict(outputs=batch.results,evidence=[batch.origin])
        require(len(answer[j]["outputs"])==len(calls),"A reply is missing")
    return answer


def flags(reply,expected):
    return [bool(o and o["ran"]and same(y,o["value"]))for y,o in zip(expected,reply["outputs"],strict=True)]


def assess(t,obs,later,ref,pred):
    require(t["id"]==pred["id"]and ref["entry_point"]==t["entry"],"Role identity")
    source,adapted=support(t["source"])
    control,_=support(ref["declaration"]+ref["canonical_solution"])
    require(digest(source.encode())==pred["observed_source"],"Program changed")
    programs=dict(pred.get("submitted",{}))
    programs["teacher"]=control
    programs["original"]=source
    tests=list(later)
    rows=[x for x,y in tests]
    hidden=set(map(key,rows))
    require(len(hidden)==len(tests)and not hidden&{key(a)for a in [*t["queries"],*(r[0]for r in t["exposed"])]},
            "Observation reused")
    expectations=[y for x,y in tests]
    grants={"none":t["exposed"]}
    for kind,issued in pred.get("queries",{}).items():
        selected=[r["index"]for r in issued]
        require(len(selected)==len(set(selected))and len(selected)<=6,"Unbounded measurement")
        grant=list(t["exposed"])
        for question in issued:
            j=question["index"]
            x=t["queries"][j]
            y=obs["values"][j]
            label=question["source"]
            require(key(x)==label["case"]and same(label["answer"],y),"Different observation")
            grant.append([x,y])
        grants[kind]=grant
    exposure_by_id={}
    for granted in grants.values():
        for x,y in granted:exposure_by_id[key(x)]=[x,y]
    public=list(exposure_by_id.values())
    calls=rows+[x for x,y in public]
    wants=expectations+[y for x,y in public]
    tested=perform(programs,t["entry"],calls)
    indices={key(x):i for i,x in enumerate(calls)}
    evidence={k:flags(data,wants)for k,data in tested.items()}
    row=dict(id=t["id"],normalized=adapted,held=len(rows),answers={},issue=pred.get("reason"),
             original=all(evidence["original"][:len(rows)]),reference=all(evidence["teacher"][:len(rows)]),
             elapsed=pred.get("timing",{}).get("total"),space=pred.get("profile"))
    for strategy,mode in assay.POLICIES.items():
        c=pred.get("choice",{}).get(strategy)
        data=dict(submitted=False,held=False,controlled=False,rank=None,discovery=False,attempts=0,questions=0)
        if c:
            grant=grants.get(mode,grants["none"])
            require(key(grant)==c["observations"],"Different training evidence")
            data.update(submitted=c["issued"],rank=c["position"],discovery=c["discovered"],
                    attempts=c["tested"],questions=c["questions"],reason=c["cause"],alternatives=c["valid"])
            if c["issued"]:
                k=c["confirmation"]
                require(c["digest"]==digest(programs[k].encode()) and c["position"]<=64,"Unbound proposal")
                given=[indices[key(x)]for x,y in grant]
                own=all(evidence[k][j]for j in given)
                held=all(evidence[k][:len(rows)])
                teacher=row["reference"] and all(evidence["teacher"][j]for j in given)
                exposed=not all(evidence["original"][j]for j in given)
                data.update(held=held and own,controlled=held and own and teacher and exposed,public_exact=own,
                   observed_failure=exposed,reference=teacher,answers=sum(evidence[k][:len(rows)]),
                   reported=len(rows),protected_test="all reserved calls",unresolved=sum(
                     v is None or not v["ran"]for v in tested[k]["outputs"][:len(rows)]))
        row["answers"][strategy]=data
    audit=dict(engines={k:digest(value.encode())for k,value in programs.items()},results=tested,claims=evidence,
               input=key(calls),expected=key(wants))
    path=BASE/"judge"/"audit"/(str(t["index"])+".json")
    atomic(path,canonical(audit))
    row["evidence"]=sha(path)
    return row



def grade(job):
    tasks,questions,later,answers,pin=open_held()
    started=time.perf_counter()
    proofs={}
    for i,task in enumerate(tasks[job::JOBS]):
        item=task["index"]
        label=str(item)+".json"
        f=BASE/"judge"/"grades"/label
        if not f.exists():
            pred=read(BASE/"proposals"/label)
            judged=assess(task,questions[task["id"]],later[task["id"]],answers[item],pred)
            atomic(f,canonical(dict(judged,version=pin)))
        r=read(f)
        require(r["version"]==pin and sha(BASE/"judge"/"audit"/label)==r["evidence"],"Changed score")
        proofs[label]=sha(f)
        if i%10==0:print("evaluated",job,i+1,round(time.perf_counter()-started,1),flush=True)
    seal(REPORT/f"evaluated-{job}.json",dict(files=proofs,edition=pin))


def compare():
    tasks,_,_,_,pin=open_held()
    papers={}
    for j in range(JOBS):
        entry=read(REPORT/f"evaluated-{j}.json")
        require(entry["edition"]==pin and not set(entry["files"])&set(papers),"Grade inconsistency")
        papers.update(entry["files"])
    data=[]
    for t in tasks:
        label=str(t["index"])+".json"
        f=BASE/"judge"/"grades"/label
        require(sha(f)==papers[label],"An answer has changed")
        data.append(read(f))
    require(len(data)==len(papers),"Absent score")
    summary={}
    rng=np.random.default_rng(5911)
    groups=rng.integers(len(data),size=(4000,len(data)))
    main=np.array([v["answers"]["discovered"]["controlled"]for v in data],int)
    for k in assay.POLICIES:
        items=[t["answers"][k]for t in data]
        diffs=main-np.asarray([v["controlled"]for v in items],int)
        summary[k]=dict(submitted=sum(v["submitted"]for v in items),
                agreement=sum(v["held"]for v in items),controlled=sum(v["controlled"]for v in items),
                alternatives=sum(v.get("alternatives",0)for v in items),effort=sum(v["attempts"]for v in items),
                acquired=sum(v["questions"]for v in items),discovered=sum(v["discovery"]for v in items),
                discovery_worked=sum(v["discovery"]and v["controlled"]for v in items),
                issues=dict(Counter(v.get("reason","unavailable")for v in items)),
                advantage=np.quantile(diffs[groups].mean(1),[.025,.975]).tolist(),
                new=int((diffs==1).sum()),lost=int((diffs==-1).sum()),
                budget={str(n):sum(s["controlled"]and s["rank"]<=n for s in items)for n in (1,4,8,16,32,64)})
        print(k,summary[k]["submitted"],summary[k]["agreement"],summary[k]["controlled"],summary[k]["budget"])
    ms=[t["elapsed"]for t in data if t.get("elapsed")is not None]
    save(REPORT/"results.json",dict(version=pin,scope="preassigned compatible calls, local experiment",
           original=164,interfaces=len(data),held=sum(t["held"]for t in data),
           removed_annotations=sum(v["normalized"]for v in data),
           observed_failures=dict(Counter(v.get("issue")for v in data if v.get("issue"))),
           unchanged=sum(v["original"]for v in data),aligned_control=sum(v["reference"]for v in data),
           timing=dict(p50=float(np.median(ms)),p95=float(np.percentile(ms,95)),total_ms=sum(ms)),
           procedures=summary,details=data))


if __name__=="__main__":
    if sys.argv[1]=="compare":compare()
    else:grade(int(sys.argv[1]))
