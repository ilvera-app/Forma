"""Post-selection replication. What does the last checkpoint change in executable behavior?"""
from studies.horizon_trials import *
from studies.horizon_compare import paired
import contextlib

OUTSIDE=STORE/"endpoint"
KIND={"creation":"integrated","diagnosis":"trained"}
PARTS=4


def weights():
    points=read(PROGRESS/RUN/"metrics.json")["records"]
    return {"start":points[0],"last":points[-1]}


def cases(kind):
    return [(i,t)for i,t in enumerate(population(kind))if kind=="diagnosis"or t["multi"]]


def plan():
    return dict(selection=sha(RESULT/"lock.json"),protocol=sha(__file__),posthoc=True,models=weights(),
                ids={k:[i for i,t in cases(k)]for k in KIND},arms=KIND,
                objective="Compare initial and last weights against locked selected outputs. No change of selection.")


def trial_more(part):
    before=read(RESULT/"endpoint-plan.json")
    require(before==plan(),"Study changed")
    for kind,arm in KIND.items():
        subset=cases(kind)[part::PARTS]
        for tag,w in weights().items():
            rounds=OUTSIDE/kind/tag
            path=MODEL/RUN/w["file"]
            require(w["sha"]==sha(path),"Unexpected endpoint")
            with subprocess.Popen([sys.executable,"-B","-u","-m","studies.endpoints","child",tag],
                                   stdin=subprocess.PIPE,stdout=subprocess.PIPE)as p:
                p.stdin.write(canonical(dict(kind=kind,index=read(PRIOR)["index"] if kind=="diagnosis"else None))+b"\n")
                p.stdin.flush()
                for pos,(i,t)in enumerate(subset):
                    f=rounds/f"{i:04}.json"
                    if f.exists():continue
                    packet=dict(arm=arm,visible=visible(t),job=job(t,kind))
                    p.stdin.write(canonical(packet)+b"\n")
                    p.stdin.flush()
                    result=json.loads(p.stdout.readline())
                    if result.get("code"):require(result["observed"]==key(packet["visible"]),"Different public calls")
                    seal(f,dict(packet=key(packet),checkpoint=w["sha"],result=result))
                    if pos%10==0:print(kind,tag,pos,flush=True)
                p.stdin.close()
            require(p.returncode==0,"Worker error")


def grade_more():
    require(plan()==read(RESULT/"endpoint-plan.json"),"Plan changed")
    receipts={}
    for k in KIND:
        for i,t in cases(k):
            for tag in weights():
                f=OUTSIDE/k/tag/f"{i:04}.json"
                receipts[str(f.relative_to(OUTSIDE))]=sha(f)
    seal(RESULT/"endpoint-lock.json",receipts)
    result={}
    for kind,arm in KIND.items():
        selected=read(RESULT/(kind+".json"))["ledger"]
        locked=read(RESULT/(kind+"-lock.json"))
        ledger=[]
        totals={}
        for i,t in cases(kind):
            main=STORE/kind/f"{i:04}.json"
            require(sha(main)==locked[str(i)],"Different main response")
            guesses={"chosen":read(main)["results"][arm]}
            for tag,w in weights().items():
                f=OUTSIDE/kind/tag/f"{i:04}.json"
                doc=read(f)
                require(doc["checkpoint"]==w["sha"]and doc["packet"]==key(dict(arm=arm,visible=visible(t),job=job(t,kind))),
                        "Different conditions")
                guesses[tag]=doc["result"]
            extra=changed(t)if "raw"in t else []
            inputs=[x for x,y in t["rows"]]+extra
            expected=[y for x,y in t["rows"]]
            batch={}
            jobs=[]
            for g in list(guesses.values())+([dict(code=t["raw"])]if extra else []):
                code=g.get("code")
                if not code or code in batch:continue
                try:lab.limits(code,t["name"])
                except Exception:continue
                batch[code]=len(jobs)
                jobs.append((code,t["name"],inputs))
            replies=lab.group(jobs,size=12)[0]if jobs else []
            gold=dict(enumerate(expected))
            if extra:gold.update({j:r["value"]for j,r in enumerate(replies[batch[t["raw"]]].results)if j>=len(expected)and r["ran"]})
            row=dict(index=i,package=t["package"],group=t["group"],arms={})
            for a,g in guesses.items():
                code=g.get("code")
                status="error"if "error"in g or code else "hold"
                if code in batch:
                    resp=replies[batch[code]].results
                    status="pass"if all(j<len(resp)and resp[j]["ran"]and lab.equal(resp[j]["value"],v)for j,v in gold.items())else "wrong"
                    if kind=="creation":
                        lines=[s[1:]for s in g["patch"].splitlines()if s.startswith("+")and not s.startswith("+++")]
                        if "\n".join(lines).strip()!=code.strip():status="patch_error"
                row["arms"][a]=status
                totals.setdefault(a,Counter())[status]+=1
            require(selected[i]["index"]==i,"Wrong reference index")
            row["replicated"]=selected[i]["arms"][arm]["status"]==row["arms"]["chosen"]
            ledger.append(row)
        comparisons={a+"_"+b:paired([(r["package"],r["arms"][a]=="pass",r["arms"][b]=="pass")for r in ledger])
                     for a,b in (("chosen","start"),("last","start"),("last","chosen"))}
        result[kind]=dict(totals=totals,comparisons=comparisons,ledger=ledger,replicated=sum(r["replicated"]for r in ledger))
        print(kind,totals,result[kind]["replicated"])
    seal(RESULT/"supplement-endpoints.json",result)


if __name__=="__main__":
    ready()
    cmd=sys.argv[1]
    if cmd=="plan":seal(RESULT/"endpoint-plan.json",plan())
    elif cmd=="child":
        from .horizon_worker import worker
        worker(MODEL/RUN/weights()[sys.argv[2]]["file"])
    elif cmd=="grade":grade_more()
    else:trial_more(int(cmd))
