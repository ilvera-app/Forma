"""Known-task diagnostic. Use the full previous evidence pool, excluding fresh calls."""
from .common_guest import oracle,primary,measure
from .common_verify import items
from .common_sources import *
from forma import unified,unified_reflect as solver,concepts as c
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
import time,warnings
def init():
    global agent
    agent=unified.Student()
def job(payload):
    rows,codes=payload
    return solver.reflect(agent,rows,[c.Term.read(t)for t in codes])
def cases():
    bank={**items(),**oracle()}
    obs=read(LOCAL/"visible.json");held=read(LOCAL/"held.json")
    return {i:obs[i]+held[i]["rest"]+v["help"]+v["unseen"]for i,v in bank.items()}
def predict():
    rows=cases();first=primary("primary");assisted={**primary("assisted"),**read(LOCAL/"intervention.json")}
    active=read(LOCAL/"active.json")
    jobs=[]
    for i,r in rows.items():
        terms=[first[i]["student"],assisted[i]["student"],active[i]["answer"]]
        jobs.append((r,[t["term"]for t in terms if t]))
    result={};t=time.perf_counter()
    with ProcessPoolExecutor(4,initializer=init)as pool:
        for j,(k,v)in enumerate(zip(rows,pool.map(job,jobs),strict=True)):
            result[k]=v
            if j%40==0:print(j,round(time.perf_counter()-t,1),flush=True)
    print(seal(OUT/"reflect.json",dict(script=sha(__file__),engine=sha(solver.__file__),cost=sum(v["cost"]for v in result.values()),
          input=key(rows),results=seal(LOCAL/"reflection.json",result))))
def grade():
    warnings.simplefilter("ignore")
    prior=cases();plan=read(LOCAL/"reflection.json")
    require(sha(LOCAL/"reflection.json")==read(OUT/"reflect.json")["results"],"Changed plan")
    fresh={k:v for part in range(4)for k,v in read(LOCAL/f"fresh-{part}.json").items()}
    tasks=[(k,plan[k]["answer"]["text"],prior[k]+v)for k,v in fresh.items()if plan[k]["answer"]]
    records,proof=measure(tasks)
    passed=[];stats=Counter()
    for (k,t),flags in records.items():
        stats["replay"]+=all(flags[:len(prior[k])])
        if flags and all(flags):
            passed.append(k)
            stats["affine_available"]+=int(bool(plan[k]["affine"]))
            stats["partition"]+=plan[k]["partition"]
            stats["novel"]+=int(plan[k]["answer"]["novel"])if "novel"in plan[k]["answer"]else int(not plan[k]["answer"]["in_archive"])
    print(len(fresh),len(tasks),len(passed),stats,seal(OUT/"reflect-score.json",dict(n=len(fresh),offered=len(tasks),
             passed=passed,details=stats,proof=proof)))
if __name__=="__main__":predict()if sys.argv[1]=="predict"else grade()
