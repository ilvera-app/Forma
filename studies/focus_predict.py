"""Freeze the three searches and check that concurrency preserves actual decisions."""
import time,os
for k in ["OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"]:os.environ[k]="1"
from concurrent.futures import ProcessPoolExecutor
from forma import focus
from forma.paths import *
from .focus_sources import OUT,LOCAL

def setup():
    global models
    models=focus.load(LOCAL,OUT)

def job(payload):
    rows,calls,mode=payload
    t=time.perf_counter()
    res=focus.infer(rows,models,mode,calls)
    return res,time.perf_counter()-t

def main():
    data=read(OUT/"data.json")
    require(sha(LOCAL/"visible.json")==data["visible"]and
            sha(LOCAL/"questions.json")==read(OUT/"questions.json")["inputs"],"Input mismatch")
    rows=read(LOCAL/"visible.json");questions=read(LOCAL/"questions.json")
    def tasks(mode,ask=False):
        return [(v,questions.get(i,[])if ask else [],mode)for i,v in rows.items()]
    times={};answers={};work={}
    def run(label,fn,args):
        t=time.perf_counter()
        replies=list(fn(job,args))
        times[label]=time.perf_counter()-t
        print(label,times[label],flush=True)
        work[label]=[dt for r,dt in replies]
        return dict(zip(rows,[r for r,dt in replies],strict=True))
    start=time.perf_counter()
    setup()
    times["serial_setup"]=time.perf_counter()-start
    serial=run("serial",map,tasks("focus"))
    start=time.perf_counter()
    with ProcessPoolExecutor(4,initializer=setup)as pool:
        cold=run("cold",pool.map,tasks("focus"))
        times["parallel_setup_and_first"]=time.perf_counter()-start
        warm=run("warm",pool.map,tasks("focus"))
        require(key(serial)==key(warm)==key(cold),"Parallel results changed")
        for mode in ("old","plain","focus"):
            answers[mode]=run(mode,pool.map,tasks(mode,True))
    for i,r in serial.items():
        w=answers["focus"][i]
        require(all(w[k]==v for k,v in r.items()if k not in ("question","query_cost")),"Question affects decision")
    print(seal(OUT/"coding-freeze.json",dict(models=sha(OUT/"risk-model.json"),data=sha(OUT/"data.json"),
         runtime=sha(focus.__file__),runner=sha(__file__),timing=times,
         questions=sha(OUT/"questions.json"),serial_parallel=key(serial),seconds=work,
         submissions=seal(LOCAL/"code.json",answers))))
if __name__=="__main__":main()
