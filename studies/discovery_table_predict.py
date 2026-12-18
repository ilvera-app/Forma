from .discovery_sources import *
from .discovery_predict import library
from forma import experience_ops as e,compiled_discovery as cd
from concurrent.futures import ProcessPoolExecutor
import time

def setup():
    global engines
    pin=read(OUT/"experience.json")
    require(pin["library"]==sha(LOCAL/"expanded.json")and pin["engine"]==sha(e.__file__),"Changed archive")
    engines={"basic":cd.Engine(),"trained":cd.Engine(library()),"expanded":cd.Engine(read(LOCAL/"expanded.json"))}

def case(data):
    shown,calls=data
    plans={}
    for name,engine in engines.items():
        t=time.perf_counter()
        predictions=[engine.predict([[x,y[j]]for x,y in shown])for j in range(len(shown[0][1]))]
        plans[name]=dict(seconds=time.perf_counter()-t,chosen=[e.select(p)for p in predictions],
              attempts=sum(p["attempts"]for p in predictions),alignment=sum(p["tests"]for p in predictions))
        if name=="expanded":
            plans[name].update(plans=predictions,question=e.query(predictions,calls))
    return plans

def review(data):
    initial,rows,observation=data
    chosen,actions,extra=e.correct(engines["expanded"],initial["expanded"]["plans"],rows,observation)
    return dict(chosen=chosen,actions=actions,extra=extra)

def run(mode):
    pin=read(OUT/"tables.json")
    for tag in ("shown","queries"):require(pin[tag]==sha(LOCAL/f"t-{tag}.json"),"Changed inputs")
    obs=read(LOCAL/"t-shown.json")
    t=time.perf_counter()
    if mode=="initial":
        calls=read(LOCAL/"t-queries.json")
        fn=case;payload=[(obs[k],calls[k])for k in obs]
    else:
        require(sha(LOCAL/"t-initial.json")==read(OUT/"t-initial.json")["results"],"Changed plan")
        require(sha(LOCAL/"t-response.json")==read(OUT/"t-response.json")["replies"],"Changed evidence")
        answers=read(LOCAL/"t-response.json");first=read(LOCAL/"t-initial.json")
        fn=review;payload=[(first[k],obs[k],answers.get(k))for k in obs]
    with ProcessPoolExecutor(4,initializer=setup)as pool:
        result=dict(zip(obs,pool.map(fn,payload),strict=True))
    print(mode,seal(OUT/f"t-{mode}.json",dict(script=sha(__file__),engine=sha(cd.__file__),seconds=time.perf_counter()-t,
          tables=sha(OUT/"tables.json"),results=seal(LOCAL/f"t-{mode}.json",result))))
if __name__=="__main__":run(sys.argv[1])
