"""Independently execute printed Python. Errors and unknowns never receive credit."""
import warnings,time
from forma import lab
from .discovery_sources import *

def replay(programs,cases):
    replies={p:[]for p in programs}
    proof=[]
    if not programs:return replies,proof
    for start in range(0,len(cases),64):
        block=cases[start:start+64]
        calls=[[lab.literal(a)for a in x]for x,y in block]
        outcomes,receipt=lab.execute(programs,"compute",calls,mode="exact",size=16,exact_types=True)
        proof.append(receipt)
        for t,r in zip(programs,outcomes,strict=True):
            require(r.source==digest(t.encode())and key(r.calls)==key(calls),"Wrong printed program")
            flags=[bool(v["ran"]and v["value"]==lab.literal(y))for v,(_,y)in zip(r.results,block)]
            replies[t].extend(flags if len(flags)==len(block)else [False]*len(block))
    return replies,proof

def work(part):
    warnings.simplefilter("ignore");t=time.perf_counter()
    fixed=read(OUT/"freeze.json");split=read(OUT/"split.json")
    require(sha(OUT/"split.json")==fixed["split"]and sha(LOCAL/"answers.json")==fixed["choices"],"Changed plan")
    for tag in ("visible","hidden","queries"):
        require(sha(LOCAL/(tag+".json"))==split[tag],"Changed table")
    public=read(LOCAL/"visible.json");hidden=read(LOCAL/"hidden.json")
    queries=read(LOCAL/"queries.json");plans=read(LOCAL/"answers.json")
    require(set(public)==set(hidden)==set(plans),"Missing task")
    extra={}
    for arm in ("fixed","active"):
        pin=read(OUT/f"revisions-{arm}.json")
        f=LOCAL/f"changed-{arm}.json"
        require(pin["answers"]==sha(f)and pin["permission"]==sha(OUT/"evidence.json"),"Changed selection")
        extra[arm]=read(f)
        require(set(extra[arm])==set(queries),"Incomplete arm")
    output={};proof=[]
    for j,k in enumerate(sorted(public)[part::4]):
        cases=public[k]+hidden[k]
        methods=dict(plans[k]["programs"])
        if k in queries:
            for tag in extra:
                choice=extra[tag][k]["chosen"]
                methods[tag]=choice["source"]if choice else None
        programs=sorted(set(t for t in methods.values()if t))
        table,receipts=replay(programs,cases)
        proof.extend(receipts)
        output[k]={tag:table.get(p,[])for tag,p in methods.items()}
        if j%20==0:print(part,j,len(receipts),round(time.perf_counter()-t,1),flush=True)
    print(seal(OUT/f"guest-{part}.json",dict(script=sha(__file__),freeze=sha(OUT/"freeze.json"),
         checks=seal(LOCAL/f"grades-{part}.json",output),receipts=proof)))
if __name__=="__main__":work(int(sys.argv[1]))
