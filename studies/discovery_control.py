"""Post-score diagnostic. Swap in legal but target-blind operations. Preserve shape, size and credits."""
from .discovery_sources import *
from .discovery_predict import library
from forma import discover as d,compiled_discovery as cd
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from .discovery_guest import replay
from .focus_grade import pairs
import random,time

SEEDS=[1387,3319,8192]
def group(path):
    return len(path),sum(type(s)is str and s.startswith("$")for op in path for s in op)

def placebo(columns,seed):
    rng=random.Random(seed)
    template=library()
    pools=defaultdict(set)
    target=defaultdict(int)
    for record in template:target[group(record["ops"])]+=1
    for _ in range(12000):
        values=rng.choice(columns)
        path=[]
        for i in range(3):
            ops=list(d.choices(values,("",)))
            rng.shuffle(ops)
            for op,p in ops:
                try:v=tuple(d.apply(x,op)for x in values)
                except d.ERRORS:continue
                if len(set(v))<2 or v==values:continue
                values=v;path.append(op);break
            else:break
            if type(values[0])is str and len(path)>1:
                shape=d.template(path);pools[group(shape)].add(shape)
        if all(len(pools[g])>=max(40,n*3)for g,n in target.items()):break
    chosen={}
    for g,n in sorted(target.items()):
        chosen[g]=rng.sample(sorted(pools[g],key=repr),n)
    return [dict(ops=chosen[group(r["ops"])].pop(),credit=r["credit"])for r in template]

def setup(banks):
    global engines
    engines={k:cd.Engine(lib)for k,lib in banks.items()}

def one(rows):
    result={}
    for k,engine in engines.items():
        t=time.perf_counter()
        q=engine.predict(rows,1600 if k=="base1600"else 1200)
        result[k]=dict(seconds=time.perf_counter()-t,attempts=q["attempts"],
           src=q["ranked"][0]["source"]if q["ranked"]else None)
    return result

def predict():
    columns=[v for task in read(LOCAL/"fit.json").values()for v in zip(*(x for x,y in task[:12]))if len(set(v))>=2]
    banks={str(seed):placebo(columns,seed)for seed in SEEDS}
    banks["base1600"]=[];banks["trained"]=library()
    print("libraries ready",flush=True)
    visible=read(LOCAL/"visible.json")
    with ProcessPoolExecutor(4,initializer=setup,initargs=(banks,))as pool:
        results=dict(zip(visible,pool.map(one,visible.values()),strict=True))
    previous=read(LOCAL/"answers.json")
    require(all(v["trained"]["src"]==previous[k]["programs"]["learn1200"]for k,v in results.items()),"Mismatch")
    print(seal(OUT/"control-freeze.json",dict(script=sha(__file__),banks=seal(LOCAL/"control-banks.json",banks),
                data=seal(LOCAL/"control.json",results))))

def guest(part):
    fixed=read(OUT/"control-freeze.json")
    require(fixed["data"]==sha(LOCAL/"control.json")and fixed["script"]==sha(__file__),"Changed control")
    results=read(LOCAL/"control.json");previous=read(LOCAL/"answers.json")
    shown=read(LOCAL/"visible.json");test=read(LOCAL/"hidden.json")
    grades=read(LOCAL/f"grades-{part}.json");proof=[];scores={}
    for i,record in grades.items():
        known={p:record[tag]for tag,p in previous[i]["programs"].items()if p}
        unseen=sorted(set(v["src"]for v in results[i].values()if v["src"]and v["src"]not in known))
        if unseen:
            new,receipts=replay(unseen,shown[i]+test[i])
            proof.extend(receipts)
            known.update(new)
        scores[i]={k:bool(v["src"]and all(known[v["src"]]))for k,v in results[i].items()}
    print(len(proof),seal(OUT/f"control-{part}.json",dict(scores=scores,proof=proof)))

def report():
    rows={k:v for i in range(4)for k,v in read(OUT/f"control-{i}.json")["scores"].items()}
    work=read(LOCAL/"control.json")
    result={}
    for tag in next(iter(rows.values())):
        result[tag]=dict(n=len(rows),hits=sum(r[tag]for r in rows.values()),
            against=pairs([r["trained"]for r in rows.values()],[r[tag]for r in rows.values()]),
            seconds=sum(w[tag]["seconds"]for w in work.values()),attempts=sum(w[tag]["attempts"]for w in work.values()))
    print(result,seal(OUT/"control.json",result))
if __name__=="__main__":
    cmd=sys.argv[1]
    if cmd=="fit":predict()
    elif cmd=="report":report()
    else:guest(int(cmd))
