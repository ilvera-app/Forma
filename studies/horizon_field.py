"""Whole-project preview trials with no patch, file names, tests or hints supplied by the judge."""
from .horizon_locations import *
from forma.horizon_project import GuidedProject
from forma.adaptive_engine import AdaptiveEngineer,Settings
from forma.history import History
from forma.project import File
import zlib,warnings,contextlib

TIMEOUT=80


def attempt(row,con,files,agent,policy,folder):
    start=time.perf_counter()
    files0={}
    missing=Counter()
    for path,h in files:
        r=con.execute("select code from sources where hash=?",(h,)).fetchone()
        if not r:
            missing["not_indexed"]+=1
            continue
        try:files0[path]=File.create(path,zlib.decompress(r[0]))
        except Exception as e:missing[type(e).__name__]+=1
    project=GuidedProject(row["id"],files0)
    project.policy=policy
    parsed=time.perf_counter()-start
    with History(Path(folder)/"events.sqlite")as history:
        result=agent.work(history,project,row["brief"],Settings(budget=320,parallel=1,dream_steps=1,deadline_ms=30000))
        audit=history.audit()
        verdict=result.brief["decision"]
        patch=result.files.get("proposal.patch",b"").decode()
        return dict(id=row["id"],repo=row["repo"],expected=len(files),files=len(files0),missing=missing,
             parsed=parsed,seconds=time.perf_counter()-start,status=verdict["status"],chosen=bool(verdict.get("chosen")),
             verdict=verdict,patch=patch,revision=project.revision,audit=audit["head"],
             evaluated=result.brief.get("totals",{}),observations=result.brief.get("adaptive_search",[]),
             unresolved=result.brief.get("unresolved",[]),scope=list(result.brief))


def one(index,folder):
    ready()
    row=sample(requests())[index]
    warnings.simplefilter("ignore")
    policy=Policy(WEIGHTS)
    agent=AdaptiveEngineer(policy)
    with contextlib.closing(open_db(row["repo"]))as con:
        files=open_tree(row["repo"])[row["id"]]
        try:
            result=attempt(row,con,files,agent,policy,folder)
            payload=canonical(result)
        except Exception as e:
            import traceback
            payload=canonical(dict(id=row["id"],repo=row["repo"],status="error",
                 error=type(e).__name__+" "+str(e)[:360],where=traceback.format_exc()[-800:]))
        sys.stdout.buffer.write(payload)


def run(j):
    ready()
    rows=sample(requests())
    for i in range(j,len(rows),PARTS):
        row=rows[i]
        path=STORE/"projects"/f"{i:04}.json"
        if path.exists():continue
        start=time.perf_counter()
        result=dict(id=row["id"],repo=row["repo"])
        with tempfile.TemporaryDirectory()as d:
            try:
                reply=subprocess.run([sys.executable,"-B","-m","studies.horizon_field","one",str(i),d],
                                     timeout=TIMEOUT,capture_output=True)
                if reply.returncode!=0:result.update(status="worker error",error=reply.stderr.decode(errors="replace")[-600:])
                else:result=json.loads(reply.stdout)
            except subprocess.TimeoutExpired:result.update(status="timeout")
            except ValueError:result.update(status="invalid response")
        require(result["id"]==row["id"],"Mixed projects")
        result.update(duration=time.perf_counter()-start,lock=sha(RESULT/"lock.json"))
        seal(path,result)
        print(i,result["status"],round(result["duration"],1),flush=True)


def summarize():
    ready()
    locks={}
    ledger=[]
    stats=Counter()
    for i,row in enumerate(sample(requests())):
        path=STORE/"projects"/f"{i:04}.json"
        r=read(path)
        require(r["id"]==row["id"] and r["lock"]==sha(RESULT/"lock.json"),"Invalid project")
        locks[str(i)]=sha(path)
        stats[r["status"]]+=1
        stats["patches"]+=int(bool(r.get("patch")))
        stats["scanned"]+=r.get("files",0)
        ledger.append({k:r[k]for k in ("id","repo","status","duration","expected","files","error","chosen","patch","missing")if k in r})
    seal(RESULT/"projects-lock.json",locks)
    seal(RESULT/"projects.json",dict(stats=stats,ledger=ledger,certified=0,reason="Upstream project tests unavailable"))
    print(stats)


if __name__=="__main__":
    if sys.argv[1]=="one":one(int(sys.argv[2]),sys.argv[3])
    elif sys.argv[1]=="grade":summarize()
    else:run(int(sys.argv[1]))
