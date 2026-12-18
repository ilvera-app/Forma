"""Run the same three target-blind operation banks on the second opened suite."""
from .discovery_sources import *
from .discovery_control import SEEDS,setup,one
from .discovery_table_grade import table_program,replay
from concurrent.futures import ProcessPoolExecutor
from forma import lab
from collections import Counter

def evaluate(shown):
    cols=[one([[x,y[j]]for x,y in shown])for j in range(len(shown[0][1]))]
    return {str(k):[c[str(k)]["src"]for c in cols]for k in SEEDS}

def predict():
    require(sha(LOCAL/"control-banks.json")==read(OUT/"control-freeze.json")["banks"],"Different control")
    banks=read(LOCAL/"control-banks.json")
    obs=read(LOCAL/"t-shown.json")
    with ProcessPoolExecutor(4,initializer=setup,initargs=({str(k):banks[str(k)]for k in SEEDS},))as pool:
        results=dict(zip(obs,pool.map(evaluate,obs.values()),strict=True))
    print(seal(OUT/"table-control-freeze.json",dict(script=sha(__file__),choices=seal(LOCAL/"t-control.json",results))))

def guest(part):
    pin=read(OUT/"table-control-freeze.json")
    require(pin["choices"]==sha(LOCAL/"t-control.json")and pin["script"]==sha(__file__),"Changed bank")
    old=read(LOCAL/"t-initial.json");new=read(LOCAL/"t-control.json");shown=read(LOCAL/"t-shown.json")
    held=read(LOCAL/"t-test.json");records=read(LOCAL/f"t-graded-{part}.json")
    scores={};runs=[]
    for i,r in records.items():
        known={}
        for tag,z in old[i].items():
            cols=[v["source"]if v else None for v in z["chosen"]]
            for j,src in enumerate(cols):
                if src:known[j,src]=r["grades"][tag]["columns"][j]
            t=table_program(cols)
            if t:known[None,t]=r["grades"][tag]["whole"]
        candidates=set()
        for cols in new[i].values():
            todo=[*enumerate(cols),(None,table_program(cols))]
            candidates.update(s for j,s in todo if s and (j,s)not in known)
        cases=shown[i]+held[i]
        outputs,proof=replay(sorted(candidates),cases)
        runs.extend(proof)
        def right(j,t):
            if not t:return False
            if (j,t)in known:return all(known[j,t])
            return all(v==lab.literal(y if j is None else y[j])for v,(x,y)in zip(outputs[t],cases,strict=True))
        scores[i]={tag:dict(whole=int(right(None,table_program(cols))),fields=sum(right(j,t)for j,t in enumerate(cols)))for tag,cols in new[i].items()}
    print(len(runs),seal(OUT/f"table-control-{part}.json",dict(scores=scores,runs=runs)))

def report():
    scores={k:v for i in range(4)for k,v in read(OUT/f"table-control-{i}.json")["scores"].items()}
    data={str(tag):dict(whole=sum(r[str(tag)]["whole"]for r in scores.values()),
         fields=sum(r[str(tag)]["fields"]for r in scores.values()))for tag in SEEDS}
    print(data,seal(OUT/"table-control.json",data))
if __name__=="__main__":
    cmd=sys.argv[1]
    if cmd=="fit":predict()
    elif cmd=="report":report()
    else:guest(int(cmd))
