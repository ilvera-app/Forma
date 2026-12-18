"""Trace the already selected expression. This diagnostic never changes the frozen policy."""
import inspect
from .common_sources import *
from forma import unified_search as u,unified
from .common_verify import items

def trace():
    held=read(LOCAL/"held.json")
    k=next(k for k in items()if held[k]["name"]=="sum-of-all-subset-xor-totals")
    card=read(LOCAL/"active.json")[k];formula=u.c.Term.read(card["answer"]["term"])
    public=read(LOCAL/"visible.json")[k];q=items()[k]
    order=q["help"]+q["unseen"]
    rows=public+[order[r["j"]]for r in card["log"]]
    agent=unified.Student()
    original=u.Search
    events={}
    class Observed(original):
        def admit(self,t,col,origin=None):
            if t in parts and t not in events:
                events[t]=dict(term=t.code,where=inspect.stack(context=0)[2].function,origin=origin,at=self.cost)
            super().admit(t,col,origin)
    parts=set(t for t in formula.parts()if t.size>1)
    result=[]
    try:
        u.Search=Observed
        for n in (2,3,len(rows)):
            v=rows[:n]
            (memory,prior),freq=agent.bank.consult(sorted(v,key=canonical))
            for tag,kn in [("none",None),("memory",(memory,{})),("prior",([],prior)),("both",(memory,prior))]:
                events.clear()
                ts,stats=u.search(v,kn)
                result.append(dict(n=n,policy=tag,position=ts.index(formula)+1 if formula in ts else None,
                      tried=stats["tried"],trace=list(events.values()),inventory=[t.code for t in memory if t in parts]))
    finally:u.Search=original
    print([(r["n"],r["policy"],r["position"])for r in result])
    print(result[3]["trace"])
    print(seal(OUT/"ablation.json",dict(script=sha(__file__),rows=result)))
if __name__=="__main__":trace()
