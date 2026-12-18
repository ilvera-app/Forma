"""Evaluate the frozen programs in a restricted guest. Keep check columns apart from final columns."""
from forma import lab,apprentice as a
from forma.paths import *
from .focus_sources import OUT,LOCAL
from .instruments import unwrap
import sys,time,warnings

def guest(ts,rows):
    args=[[lab.literal(a)for a in x]for x,y in rows]
    replies,receipt=lab.execute(ts,"compute",args,mode="exact",size=36,exact_types=True)
    table=[]
    for t,r in zip(ts,replies,strict=True):
        require(r.source==digest(t.encode())and key(r.calls)==key(args),"Changed program")
        flags=[]
        for (_,y),v in zip(rows,r.results):
            try:flags.append(a.same(y,unwrap(v["value"]))if v["ran"]else None)
            except (TypeError,KeyError,IndexError,ValueError):flags.append(None)
        table.append(flags if len(flags)==len(rows)else [None]*len(rows))
    return table,receipt

def main(part):
    warnings.simplefilter("ignore")
    start=time.perf_counter()
    fixed=read(OUT/"review-freeze.json")
    require(sha(LOCAL/"review.json")==fixed["answers"]and sha(OUT/"challenge.json")==fixed["challenge"],"Changed")
    pin=read(OUT/"challenge.json")
    require(sha(LOCAL/"verification.json")==pin["future"]and sha(LOCAL/"challenge.json")==pin["visible"],"Changed inputs")
    obs=read(LOCAL/"challenge.json");tests=read(LOCAL/"verification.json")
    answers=read(LOCAL/"review.json")
    require(set(obs)==set(tests)==set(answers),"Missing task")
    checks={};last={};runs=[]
    for j,k in enumerate(sorted(obs)[part::4]):
        cases=obs[k]+tests[k]["check"]
        rows=cases+tests[k]["final"]
        ts=answers[k]["programs"]
        flags=[[]for t in ts]
        if ts:
            for offset in range(0,len(rows),80):
                block,r=guest(ts,rows[offset:offset+80])
                runs.append(r)
                for dest,src in zip(flags,block,strict=True):dest.extend(src)
        checks[k]=[r[:len(cases)]for r in flags]
        last[k]=[r[len(cases):]for r in flags]
        if j%30==0:print(part,j,len(runs),round(time.perf_counter()-start,1),flush=True)
    print(seal(OUT/f"review-{part}.json",dict(script=sha(__file__),freeze=sha(OUT/"review-freeze.json"),runs=runs,
        checks=seal(LOCAL/f"verify-{part}.json",checks),final=seal(LOCAL/f"final-{part}.json",last))))
if __name__=="__main__":main(int(sys.argv[1]))
