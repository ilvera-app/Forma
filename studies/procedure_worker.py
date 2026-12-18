import json,sys,time
from forma import procedures as p,procedure_memory as mem

def solve(job):
    mode=job["mode"]
    pairs=job["pairs"]
    if mode!="fixed":return mem.solve(5,pairs,mode)
    start=time.perf_counter_ns()
    model=mem.skills()
    library=model["library"]
    gains=[r["gains"] for r in model["examples"] if "gains" in r]
    order=sorted(range(len(library)),key=lambda i:-sum(r[i] for r in gains))[:5]
    k=p.search(5,pairs,[library[j] for j in order],limit=12000)
    return dict(k,selected=order,elapsed=time.perf_counter_ns()-start)

if __name__=="__main__":
    mem.skills()
    for line in sys.stdin:
        print(json.dumps(solve(json.loads(line))),flush=True)
