"""Parity check against the actual frozen proposals, with reversed evidence and generated tasks."""
import os,time,statistics
for k in ["OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"]:os.environ[k]="1"
from concurrent.futures import ProcessPoolExecutor
from forma import focus_fast as fast,focus_search as s,focus
from forma.paths import *
from .focus_sources import OUT,LOCAL
from .focus_teacher import world

def start():
    global weights
    weights=focus.load(LOCAL,OUT)

def run_one(item):
    rows,quick=item
    q=fast if quick else s
    ts,n=q.propose(rows,weights[0])
    return [[t.source(len(rows[0][0]))for t in ts],n]

def main():
    start()
    freeze=read(OUT/"coding-freeze.json")
    require(sha(LOCAL/"code.json")==freeze["submissions"],"Changed programs")
    frozen=read(LOCAL/"code.json")["focus"]
    rows=read(LOCAL/"visible.json")
    target=[[frozen[k]["programs"],frozen[k]["used"]]for k in rows]
    other=[item[0][:2]for i in range(15000,15300)if(item:=world(i))]
    cases=list(rows.values())
    times={}
    def timed(label,fn,quick):
        t=time.perf_counter()
        replies=list(fn(run_one,[(r,quick)for r in cases]))
        dt=time.perf_counter()-t
        require(target==replies,"Proposal mismatch")
        times.setdefault(label,[]).append(dt)
        print(label,dt,flush=True)
    with ProcessPoolExecutor(4,initializer=start)as pool:
        timed("cold",pool.map,True)
        require(target==list(pool.map(run_one,[(r[::-1],True)for r in cases])),"Order effect")
        require(list(pool.map(run_one,[(r,False)for r in other]))==
                list(pool.map(run_one,[(r,True)for r in other])),"Synthetic parity failed")
        for i in range(3):
            for quick in ((False,True)if i!=1 else(True,False)):
                tag="fast"if quick else "reference"
                timed(tag+"_parallel",pool.map,quick)
                timed(tag+"_serial",map,quick)
    print(seal(OUT/"speed.json",dict(seconds=times,median={k:statistics.median(v)for k,v in times.items()},
        trials=len(target),extra=len(other),target=key(target),script=sha(__file__),engine=sha(fast.__file__))))
if __name__=="__main__":main()
