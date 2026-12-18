"""Identical cached public interventions. Measure selection only, not discovery or verification."""
from .delta_human import setup,load,H,read
from discovery.consequence_search import solve
from discovery.joint_goals import Agenda
from discovery.delta_memory import Protected
from discovery.delta_rules import D,P
from forma.paths import seal,STATE
import numpy as np,time,warnings,random
def main():
    warnings.simplefilter("ignore")
    pool=[]
    for i,v in enumerate(read(H/"public.json")):
        src,actions,new,old=setup(i,v)
        if old["answers"]and actions:pool.append((src,actions,new,old))
    state=read(STATE/"joint-v1/bugs/joint/30.json")["after"]
    trained=load("stable")
    updated=Protected.restore(P/"repairs/stream1.npz")
    def measure(arm):
        start=time.perf_counter()
        total=0
        for src,actions,new,old in pool:
            bits=old["baseline"][0]
            if arm=="old":
                res=Agenda(dict(core=state)).solve(src,actions,bits,lambda j:old["answers"][j],None,hierarchy=False)
                total+=len(res["trace"])
            else:
                net=updated if arm=="updated"else trained
                res,_=solve(net,src,(bits,new["visits"]),actions,lambda ids:old["answers"][ids[0]],combine=False)
                total+=len(res["log"])
        return time.perf_counter()-start,total
    stats={a:[]for a in ["old","trained","updated"]}
    for i in range(6):
        keys=list(stats)
        random.Random(i).shuffle(keys)
        for a in keys:
            sec,n=measure(a)
            if i:stats[a].append([sec,n])
    median={k:float(np.median([s for s,n in v]))for k,v in stats.items()}
    print(len(pool),median)
    seal(D/"latency.json",dict(n=len(pool),samples=stats,median=median))
if __name__=="__main__":main()
