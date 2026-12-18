from forma import focus_pool as engine
from forma.paths import *
from .focus_sources import LOCAL,OUT
import time,statistics

def main():
    visible=read(LOCAL/"challenge.json")
    target=read(LOCAL/"review.json")
    require(sha(LOCAL/"review.json")==read(OUT/"review-freeze.json")["answers"],"Unfrozen target")
    times={}
    for workers in (1,4):
        laps=[]
        with engine.Pool(workers)as pool:
            for i in range(3):
                start=time.perf_counter()
                predictions=pool.predict(list(visible.values()))
                laps.append(time.perf_counter()-start)
                require(key(dict(zip(visible,predictions,strict=True)))==key(target),"Changed decision")
                print(workers,i,laps[-1],flush=True)
        times[str(workers)]=dict(cold=laps[0],warm=laps[1:],median=statistics.median(laps[1:]))
    print(seal(OUT/"pool.json",dict(times=times,n=len(visible),script=sha(__file__),runtime=sha(engine.__file__),
        target=key(target))))
if __name__=="__main__":main()
