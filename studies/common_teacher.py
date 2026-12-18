"""Induce from observations only, including failures. Preserve content-addressed batches."""
import time,sys,warnings
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from forma import unified_search as u
from .common_sources import *

def lesson(payload):
    sid,rows=payload
    solutions,work=u.search(rows)
    terms=[]
    for t in solutions:
        if not all(u.c.same(u.eval_term(t,x),y)for x,y in rows):continue
        require(u.c.Term.read(t.code).identity==t.identity,"Bad round trip")
        terms.append(t.code)
    return sid,dict(terms=terms,stats=work)

def train():
    require(read(OUT/"classroom.json")["examples"]==sha(LOCAL/"fit.json"),"Changed classroom")
    data=read(LOCAL/"fit.json");t=time.perf_counter()
    ordered=sorted(data,key=lambda i:-len(canonical(data[i])))
    with ProcessPoolExecutor(4)as pool:
        results={}
        for start in range(0,len(data),80):
            f=LOCAL/f"trace-{start}.json"
            if f.exists():
                z=read(f)
                require(z["search"]==sha(u.__file__)and z["classroom"]==sha(OUT/"classroom.json"),"Changed block")
                part=z["part"]
            else:
                part=dict(pool.map(lesson,[(i,data[i])for i in ordered[start:start+80]]))
                seal(f,dict(search=sha(u.__file__),classroom=sha(OUT/"classroom.json"),part=part))
            results.update(part)
            print(len(results),sum(bool(v["terms"])for v in results.values()),round(time.perf_counter()-t,1),flush=True)
    require(set(data)==set(results),"Missing lessons")
    print(seal(OUT/"teacher.json",dict(script=sha(__file__),engine=sha(u.__file__),classroom=sha(OUT/"classroom.json"),
          trace=seal(LOCAL/"trace.json",results),elapsed=time.perf_counter()-t)))
if __name__=="__main__":train()
