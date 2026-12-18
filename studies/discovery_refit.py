from .discovery_sources import *
from forma import learn_ops
import time
def main():
    tasks=read(LOCAL/"fit.json")
    target=read(OUT/"library.json")
    require(sha(LOCAL/"fit.json")==read(OUT/"fit.json")["data"],"Input drift")
    times={}
    for n in (1,4):
        with learn_ops.Classroom(n)as pool:
            for tag in ("cold","warm","incremental"):
                if tag=="warm":pool.memo.clear()
                t=time.perf_counter()
                model,logs,trained=pool.fit(tasks)
                seconds=time.perf_counter()-t
                require(key(model)==target["weights"]and key(logs)==target["logs"],"Induction drift")
                require(trained==(0 if tag=="incremental"else len(tasks)),"Unexpected cache")
                times[str(n)+tag]=seconds
                print(n,tag,trained,seconds,flush=True)
    print(seal(OUT/"refit.json",dict(script=sha(__file__),engine=sha(learn_ops.__file__),
        source=sha(OUT/"library.json"),timings=times)))
if __name__=="__main__":main()
