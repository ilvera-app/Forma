"""The observation service releases only one result per authorized query."""
from .common_guest import oracle,primary
from .common_verify import items
from .common_sources import *
from forma import unified_inquiry as q,unified
from concurrent.futures import ProcessPoolExecutor
import time

def init():
    global agent
    agent=unified.Student()
def job(payload):
    shown,pool=payload
    released=set()
    def owner(j):
        require(j not in released and 0<=j<len(pool)and len(released)<6,"Out of scope")
        released.add(j)
        return pool[j][1]
    decision=q.inquire(agent,shown,[x for x,y in pool],owner)
    require(set(e["j"]for e in decision["log"])==released,"Missing audit")
    return decision
def main():
    obs=read(LOCAL/"visible.json")
    bank={**oracle(),**items()}
    require(len(bank)==178,"Missing tasks")
    payload=[(obs[k],v["help"]+v["unseen"])for k,v in bank.items()]
    answers={};t=time.perf_counter()
    with ProcessPoolExecutor(4,initializer=init)as p:
        for i,(k,d)in enumerate(zip(bank,p.map(job,payload),strict=True)):
            answers[k]=d
            if i%30==0:print(i,round(time.perf_counter()-t,1),flush=True)
    print(seal(OUT/"active.json",dict(script=sha(__file__),runtime=sha(q.__file__),model=sha(OUT/"selector.json"),
           contract=sha(HOME/"studies/INDUCE_ACTIVE.md"),n=len(bank),answers=seal(LOCAL/"active.json",answers))))
if __name__=="__main__":main()
