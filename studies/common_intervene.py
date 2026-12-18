"""Re-run the unchanged student with owner-approved observations only."""
from .common_predict import init,solve
from .common_sources import *
from concurrent.futures import ProcessPoolExecutor
import time

def main():
    owner=read(OUT/"strong.json")
    require(owner["offered"]==sha(LOCAL/"strong-help.json"),"Changed evidence")
    obs=read(LOCAL/"visible.json")
    replies=read(LOCAL/"strong-help.json")
    t=time.perf_counter();answers={}
    with ProcessPoolExecutor(4,initializer=init)as pool:
        for i,(k,item)in enumerate(zip(replies,pool.map(solve,[obs[k]+r for k,r in replies.items()]),strict=True)):
            answers[k]=item
            if i%80==0:print(i,round(time.perf_counter()-t,1),flush=True)
    print(seal(OUT/"intervention.json",dict(script=sha(__file__),runtime=sha(HOME/"studies/common_predict.py"),
        models=sha(OUT/"selector.json"),evidence=sha(OUT/"strong.json"),answers=seal(LOCAL/"intervention.json",answers))))
if __name__=="__main__":main()
