"""Keep the declared timeouts. Separately test whether more time alone produces an edit."""
from studies.horizon_field import *


def review():
    ready()
    baseline=read(RESULT/"supplement-original-projects.json")["rows"]
    rows=sample(requests())
    out=[]
    for i,r in enumerate(rows):
        if "timeout" not in (baseline[r["id"]]["original"],baseline[r["id"]]["trained"]):continue
        for name,module in (("original","field_control"),("trained","horizon_field")):
            path=STORE/"extension"/f"{i:04}-{name}.json"
            if not path.exists():
                start=time.perf_counter()
                with tempfile.TemporaryDirectory()as d:
                    try:
                        run=subprocess.run([sys.executable,"-B","-u","-m","studies."+module,"one",str(i),d],
                                       capture_output=True,timeout=210)
                        require(run.returncode==0,run.stderr.decode(errors="replace")[-200:])
                        result=json.loads(run.stdout)
                    except subprocess.TimeoutExpired:result=dict(id=r["id"],status="timeout")
                result["duration"]=time.perf_counter()-start
                seal(path,result)
            data=read(path)
            require(data["id"]==r["id"],"Unknown task")
            out.append(dict(id=r["id"],arm=name,status=data["status"],duration=data["duration"],
                 patch=bool(data.get("patch")),result=sha(path)))
            print(out[-1],flush=True)
    seal(RESULT/"supplement-timeouts.json",dict(posthoc=True,source=sha(__file__),rows=out))


if __name__=="__main__":review()
