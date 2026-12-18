"""Post-selection replay of the exact 84 requests with the original project engine."""
from studies.horizon_field import *
from forma.engine import Engineer

TARGET=STORE/"original-field"


def control(index,folder):
    warnings.simplefilter("ignore")
    row=sample(requests())[index]
    agent=Engineer()
    with contextlib.closing(open_db(row["repo"]))as con:
        files=open_tree(row["repo"])[row["id"]]
        result=attempt(row,con,files,agent,None,folder)
    sys.stdout.buffer.write(canonical(result))


def predict(j):
    for i,row in enumerate(sample(requests())):
        if i%PARTS!=j:continue
        path=TARGET/f"{i:04}.json"
        if path.exists():continue
        start=time.perf_counter()
        result=dict(id=row["id"],repo=row["repo"])
        with tempfile.TemporaryDirectory()as d:
            try:
                reply=subprocess.run([sys.executable,"-B","-m","studies.field_control","one",str(i),d],
                                     timeout=TIMEOUT,capture_output=True)
                if reply.returncode!=0:result.update(status="worker error",error=reply.stderr.decode(errors="replace")[-600:])
                else:result=json.loads(reply.stdout)
            except subprocess.TimeoutExpired:result.update(status="timeout")
            except ValueError:result.update(status="invalid response")
        require(result["id"]==row["id"],"Mixed projects")
        result["duration"]=time.perf_counter()-start
        seal(path,result)
        print(i,result["status"],flush=True)


def summarize_control():
    report={}
    stats=Counter()
    for i,row in enumerate(sample(requests())):
        f=TARGET/f"{i:04}.json"
        base=read(f)
        rerun=read(STORE/"projects"/f"{i:04}.json")
        require(base["id"]==rerun["id"]==row["id"],"IDs differ")
        if "revision"in base and "revision"in rerun:
            require(base["revision"]==rerun["revision"],"Source differs")
            stats["matched_tree"]+=1
        stats[base["status"]]+=1
        stats["patches"]+=int(bool(base.get("patch")))
        report[row["id"]]=dict(response=sha(f),original=base["status"],trained=rerun["status"])
    seal(RESULT/"supplement-original-projects.json",dict(posthoc=True,source=sha(__file__),rows=report,totals=stats))
    print(stats)


if __name__=="__main__":
    ready()
    if sys.argv[1]=="one":control(int(sys.argv[2]),sys.argv[3])
    elif sys.argv[1]=="grade":summarize_control()
    else:predict(int(sys.argv[1]))
