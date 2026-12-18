"""Exact parity and increased-budget control. Reuse earlier guest checks for identical code."""
from .discovery_predict import *
from forma.compiled_discovery import Engine
from forma import compiled_discovery as cd
from .discovery_guest import replay
from statistics import median

def setup():
    global blank,trained
    blank=Engine();trained=Engine(library())
def job(payload):
    rows,tag,budget=payload
    t=time.perf_counter()
    res=(trained if tag=="learn"else blank).predict(rows,budget)
    return res,time.perf_counter()-t

def speed():
    rows=read(LOCAL/"visible.json");fixed=read(LOCAL/"answers.json")
    require(sha(LOCAL/"answers.json")==read(OUT/"freeze.json")["choices"],"Changed plan")
    times={};cpu={};widen={}
    with ProcessPoolExecutor(4,initializer=setup)as pool:
        for tag,n in [("learn",1200),("base",1200),("base",3600),("learn",1200),("base",1200),
                      ("learn",1200),("base",3600),("base",1200),("learn",1200)]:
            label=tag+str(n);t=time.perf_counter()
            cards=list(pool.map(job,[(r,tag,n)for r in rows.values()],chunksize=2))
            seconds=time.perf_counter()-t
            print(label,seconds,flush=True)
            times.setdefault(label,[]).append(seconds)
            cpu.setdefault(label,[]).append(sum(c[1]for c in cards))
            for k,(q,dt)in zip(rows,cards,strict=True):
                src=q["ranked"][0]["source"]if q["ranked"]else None
                if n==3600:
                    require(k not in widen or widen[k]["source"]==src,"Unstable")
                    widen[k]=dict(source=src,attempts=q["attempts"])
                    continue
                require(fixed[k]["programs"][label]==src,"Top choice changed")
                if tag=="learn":
                    old=fixed[k]["initial"]
                    require(key(q)==key({k:old[k]for k in q}),"Plan changed")
    print(seal(OUT/"speed.json",dict(script=sha(__file__),engine=sha(cd.__file__),wall=times,
        work=cpu,extra=seal(LOCAL/"extra.json",widen),target=sha(OUT/"freeze.json"))))

def wider(part):
    require(sha(LOCAL/"extra.json")==read(OUT/"speed.json")["extra"],"Changed result")
    original=read(LOCAL/"answers.json")
    extra=read(LOCAL/"extra.json");obs=read(LOCAL/"visible.json");later=read(LOCAL/"hidden.json")
    checks=read(LOCAL/f"grades-{part}.json");proof=[];scores={}
    for k,item in checks.items():
        src=extra[k]["source"]
        if not src:scores[k]=False;continue
        tag=next((t for t,v in original[k]["programs"].items()if v==src),None)
        if tag is not None:flags=item[tag]
        else:
            result,p=replay([src],obs[k]+later[k])
            flags=result[src];proof.extend(p)
        scores[k]=bool(flags and all(flags))
    print(sum(scores.values()),len(proof),seal(OUT/f"wider-{part}.json",dict(scores=scores,proof=proof)))
if __name__=="__main__":speed()if sys.argv[1]=="speed"else wider(int(sys.argv[1]))
