"""Evaluate the printed code in restricted Python. Missing outcomes are failures."""
from .common_sources import *
from forma import lab,concepts
from collections import Counter
import warnings,time
MODES=("old","base","short","student")

def primary(mode):
    f=LOCAL/f"{mode}.json";pin=read(OUT/f"{mode}-freeze.json")
    require(pin["answers"]==sha(f)and pin["source"]==sha(OUT/"external.json"),"Changed choices")
    return read(f)

def oracle():
    out={}
    for i in range(2):
        f=LOCAL/f"oracle-{i}.json"
        require(sha(f)==read(OUT/f"owner-{i}.json")["responses"],"Changed evidence")
        out.update(read(f))
    return out

def measure(tasks):
    receipts=[];result={}
    for i in range(0,len(tasks),400):
        block=tasks[i:i+400]
        payload=[(p,"compute",[x for x,y in rows])for k,p,rows in block]
        readings,cost=lab.group(payload,size=28)
        receipts.append(cost)
        for (k,p,rows),r in zip(block,readings,strict=True):
            require(r.source==digest(p.encode())and key(r.calls)==key([x for x,y in rows]),"Wrong guest")
            hits=[v["ran"]and concepts.same(v["value"],y)for v,(_,y)in zip(r.results,rows)]
            result[k,p]=hits if len(hits)==len(rows)else [False]*len(rows)
    return result,receipts

def run(mode,part):
    warnings.simplefilter("ignore");t=time.perf_counter()
    meta=read(OUT/"external.json")
    for tag in ("held","visible"):require(sha(LOCAL/(tag+".json"))==meta[tag],"Changed rows")
    held=read(LOCAL/"held.json");obs=read(LOCAL/"visible.json")
    plans=primary(mode);extra=oracle()
    expected={k for k,v in obs.items()if len(v)==(1 if mode=="single"else 2)}
    require(set(plans)==(set(extra)if mode=="assisted"else expected),"Missing tasks")
    pending=[];items={}
    for i in sorted(plans)[part::4]:
        job=plans[i]
        require(job["stats"]["tried"]<=4000 and job["plain_cost"]["tried"]<=4000,"Unfair cap")
        rows=obs[i]+held[i]["rest"]
        if i in extra:rows=rows+extra[i]["help"]+extra[i]["unseen"]
        methods={k:job[k]["text"]if job[k]else None for k in MODES}
        items[i]=methods
        for program in sorted(set(p for p in methods.values()if p)):
            try:lab.limits(program,"compute")
            except (ValueError,SyntaxError,RecursionError):continue
            pending.append((i,program,rows))
    print(mode,part,len(pending),flush=True)
    table,proof=measure(pending)
    results={i:{tag:table.get((i,p),[])for tag,p in cards.items()}for i,cards in items.items()}
    print(round(time.perf_counter()-t,1),seal(OUT/f"{mode}-check-{part}.json",dict(script=sha(__file__),
        source=sha(OUT/f"{mode}-freeze.json"),receipts=proof,checked=seal(LOCAL/f"{mode}-flags-{part}.json",results))))
if __name__=="__main__":run(sys.argv[1],int(sys.argv[2]))
