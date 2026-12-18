"""Repeated re-ranking with a fresh checkpoint on each pass."""
from discovery.replay_index import ReplayIndex
from discovery.structural_growth import restore,features,describe,D,np
from discovery.growth_rank import Relative
from .growth_learning import load
from forma.paths import STATE,seal,sha
from threadpoolctl import threadpool_limits
import time,statistics
def run():
    data=[(v["source"],v["baseline"],v["actions"])for v in load("growth","fresh")]
    results={}
    for mode in ["previous","new"]:
        cache=ReplayIndex(structural=mode=="new")
        checkpoints=[restore(j)if mode=="new"else Relative.restore(STATE/f"delta-v1/curve/relative-{j}.npz")for j in range(7)]
        raw=features if mode=="new"else describe
        times=[]
        for m in checkpoints:
            t=time.perf_counter()
            out=[m.rank(cache.get(*v))for v in data]
            times.append(time.perf_counter()-t)
            for x,v in zip(out,data):np.testing.assert_array_equal(x,m.rank(raw(*v)))
        results[mode]=dict(cold=times[0],median=statistics.median(times[1:]),seconds=times,bytes=cache.size)
    print(results)
    if not (D/"replay-time.json").exists():seal(D/"replay-time.json",dict(results=results,index=sha(__file__)))
if __name__=="__main__":
    with threadpool_limits(limits=1):run()
