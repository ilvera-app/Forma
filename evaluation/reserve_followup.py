"""Post-score development. Reuse existing public reports and parent-side traces."""
from .sense_read import *
from discovery.value_repair import solve
def work(i):
    pkt=read(P/f"reserve-intake/{i}.json")
    r=read(P/"reserve-public.json")[i]
    if "test"in pkt:
        pkt["source"]=project(r)
        result=solve(pkt,r["brief"])
        print(i,result,flush=True)
        return seal(P/f"diagnosis/{i}.json",dict(arms=dict(proposal=result)))
    return seal(P/f"diagnosis/{i}.json",dict(arms={}))
if __name__=="__main__":
    with ProcessPoolExecutor(3)as pool:outputs=list(pool.map(work,range(read(D/"reserve-cases.json")["n"])))
    seal(D/"diagnosis-lock.json",dict(files=[sha(__file__),sha(HOME/"discovery/value_repair.py")],predictions=outputs))
