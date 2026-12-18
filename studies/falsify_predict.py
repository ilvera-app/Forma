from concurrent.futures import ProcessPoolExecutor
from forma import focus_review as review
from forma.paths import *
from .focus_sources import LOCAL,OUT
import time

def init():
    global bank
    bank=review.load(LOCAL,OUT)
def predict(rows):return review.predict(rows,bank)
if __name__=="__main__":
    pin=read(OUT/"challenge.json")
    require(sha(LOCAL/"challenge.json")==pin["visible"]and sha(OUT/"within.json")==pin["weights"],"Changed")
    rows=read(LOCAL/"challenge.json")
    start=time.perf_counter()
    with ProcessPoolExecutor(4,initializer=init)as pool:
        results=dict(zip(rows,pool.map(predict,rows.values()),strict=True))
    print(len(results),sum(bool(r["programs"])for r in results.values()),round(time.perf_counter()-start,1),
          seal(OUT/"review-freeze.json",dict(script=sha(__file__),runtime=sha(review.__file__),
              challenge=sha(OUT/"challenge.json"),answers=seal(LOCAL/"review.json",results))))
