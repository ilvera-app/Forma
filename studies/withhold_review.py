"""Post-selection reliability probe. Can the application withhold when evidence is missing or contradictory?"""
from studies.horizon_trials import *
import warnings


def probes(t):
    public=visible(t)
    x,y=public[0]
    z=next((v for a,v in public if type(v)is type(y) and not lab.equal(v,y)),None)
    if z is None:
        if type(y)is int:z=y+1
        elif type(y)is float:z=y+1.25
        elif type(y)is bool:z=not y
        elif type(y)is str:z=y+"?"
        elif type(y)is list:z=y[:-1]if y else [1]
        else:z=False
    require(not lab.equal(y,z),"Expected a contradiction")
    return dict(none=[],single=public[:1],conflict=public+[[x,z]],reversed_conflict=[[x,z]]+public)


def run_worker(j):
    tasks=population("creation")
    with subprocess.Popen([sys.executable,"-B","-u","-m","studies.horizon_worker"],
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE)as p:
        p.stdin.write(canonical(dict(kind="creation"))+b"\n")
        p.stdin.flush()
        for i,t in enumerate(tasks):
            if not t["multi"]or i%4!=j:continue
            f=STORE/"boundaries"/f"{i:04}.json"
            if f.exists():continue
            results={}
            for arm,x in probes(t).items():
                packet=dict(arm="integrated",job=job(t,"creation"),visible=x)
                p.stdin.write(canonical(packet)+b"\n")
                p.stdin.flush()
                answer=json.loads(p.stdout.readline())
                status="submitted" if answer.get("code")or answer.get("patch")else "error"if "error"in answer else "held"
                results[arm]=dict(packet=key(packet),status=status,answer=answer)
            seal(f,results)
        p.stdin.close()
    require(p.returncode==0,"Worker error")


def review():
    stamps={}
    counts=defaultdict(Counter)
    reasons=defaultdict(Counter)
    tasks=population("creation")
    for i,t in enumerate(tasks):
        if not t["multi"]:continue
        f=STORE/"boundaries"/f"{i:04}.json"
        stamps[str(i)]=sha(f)
        responses=read(f)
        for arm,x in probes(t).items():
            doc=responses[arm]
            require(doc["packet"]==key(dict(arm="integrated",job=job(t,"creation"),visible=x)),"Different evidence")
            counts[arm][doc["status"]]+=1
            r=doc["answer"]
            reasons[arm][r.get("reason",r.get("error","unknown")[:120])]+=1
    seal(OUT/"reliability.json",dict(posthoc=True,source=sha(__file__),stamps=stamps,totals=counts,reasons=reasons,
                                    weights=sha(WEIGHTS),original=sha(RESULT/"creation.json")))
    print(counts)


if __name__=="__main__":
    from collections import defaultdict
    ready()
    if sys.argv[1]=="grade":review()
    else:run_worker(int(sys.argv[1]))
