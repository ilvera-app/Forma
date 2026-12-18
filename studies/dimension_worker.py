import json,sys
from forma import dimension_search as search,procedure_memory as mem

if __name__=="__main__":
    mem.skills()
    for line in sys.stdin:
        job=json.loads(line)
        mode=job["mode"]
        pairs=job["pairs"]
        k=mem.solve(7,pairs,mode) if mode in ("scratch","always") else search.search(7,pairs,mode=mode)
        print(json.dumps(k),flush=True)
