"""Extra feedback study. Ninety-six off-policy transitions. Never ask about test actions."""
from forma.paths import *
from .long_induction import scenario,design as worlds,D as ROOT,P as STATE0,HORIZONS
from discovery.transition_memory import fit,predict
import numpy as np,secrets,sys
from concurrent.futures import ProcessPoolExecutor
P=STATE0/"feedback"
D=ROOT/"feedback"

def design():
    path=D/"design.json"
    files={f:sha(HOME/f)for f in ["evaluation/long_practice.py","evaluation/long_induction.py",
        "discovery/transition_memory.py","results/induction-v1/horizon/design.json"]}
    if not path.exists():
        seal(path,dict(files=files,seed=secrets.randbits(51),criterion=
            "32 initial transitions vs 32+96. All new practice controls disjoint from evaluation controls. Independent starts. Active vs random equal budget. Report exact states and paths. No editing benchmark weights."))
    p=read(path)
    require(p["files"]==files,"changed")
    return p

def codes(v):
    return (v>0)@(1<<np.arange(v.shape[-1]))
def measurements(obs,z,pool,observe,rng,active):
    x=obs.copy()
    y=z.copy()
    available=np.arange(len(pool))
    for _ in range(3):
        coin=rng.random(len(available))
        if active:
            guess=predict(fit(x,y),pool[available])[0]
            uncertainty=1-abs(guess).mean(1)
            priority=uncertainty+.2*coin
        else:priority=coin
        select=priority.argsort()[-32:]
        indices=available[select]
        x=np.vstack([x,pool[indices]])
        y=np.vstack([y,observe(indices)])
        available=np.delete(available,select)
    return fit(x,y)

def worker(item):
    job,seed=item
    x,z,grid,step=scenario(*job)
    # Construct only legal experiments. No evaluation control occurs in pool.
    allx=((np.arange(4096)[:,None]>>np.arange(12))&1)*2-1
    pool=allx[~np.isin(codes(allx[:,8:]),codes(grid[:,8:]))&~np.isin(codes(allx),codes(x))]
    books={"cold":fit(x,z)}
    record={}
    for arm in ["random","active"]:
        paid=set()
        def ask(idx):
            require(len(set(idx))==len(idx)==32 and not paid.intersection(idx)and len(paid)<=64,"budget")
            paid.update(idx)
            return step(pool[idx])
        books[arm]=measurements(x,z,pool,ask,np.random.default_rng(seed),arm=="active")
        require(len(paid)==96 and not np.isin(codes(pool[list(paid),8:]),codes(grid[:,8:])).any(),"overlap")
        record[arm]=sorted(map(int,codes(pool[list(paid)])))
    outputs={k:codes(predict(v,grid)[0]).tolist()for k,v in books.items()}
    return dict(paid=record,outputs=outputs)

def run(p):
    jobs=[(j,p["seed"]+i)for i,j in enumerate(worlds()["jobs"])]
    with ProcessPoolExecutor(3)as workers:
        if not (P/"predictions.json").exists():seal(P/"predictions.json",list(workers.map(worker,jobs)))
    seal(D/"lock.json",dict(pin=sha(D/"design.json"),out=sha(P/"predictions.json")))
def grade(p):
    require(read(D/"lock.json")==dict(pin=sha(D/"design.json"),out=sha(P/"predictions.json")),"lock")
    ledger=[]
    for i,(job,row)in enumerate(zip(worlds()["jobs"],read(P/"predictions.json"),strict=True)):
        x,z,grid,step=scenario(*job)
        y=codes(step(grid))
        rng=np.random.default_rng(p["seed"]+50000+i)
        ids=rng.choice(np.flatnonzero(~np.isin(codes(grid),codes(x))),64,replace=False)
        tables={name:np.asarray(v)for name,v in row["outputs"].items()}
        truth=ids//8
        prediction={k:truth.copy()for k in tables}
        alive={k:np.ones(len(ids),bool)for k in tables}
        for t in range(1,129):
            event=ids%8 if t==1 else rng.integers(8,size=64)
            truth=y[8*truth+event]
            for k,table in tables.items():
                prediction[k]=table[8*prediction[k]+event]
                alive[k]&=prediction[k]==truth
            if t in HORIZONS:
                ledger.append(dict(family=job[0],horizon=t,path={k:int(v.sum())for k,v in alive.items()},
                    endpoint={k:int((v==truth).sum())for k,v in prediction.items()}))
    totals={}
    for t in HORIZONS:
        rows=[r for r in ledger if r["horizon"]==t]
        stats={k:{a:sum(r[k][a]for r in rows)for a in tables}for k in ["endpoint","path"]}
        for alt in ["random","cold"]:
            delta=np.array([r["endpoint"]["active"]-r["endpoint"][alt]for r in rows])/64
            stats["vs_"+alt]=np.quantile(np.random.default_rng(77).choice(delta,(5000,len(rows))).mean(1),[.025,.975]).tolist()
        totals[t]=stats
        print(t,stats["endpoint"],stats["path"])
    seal(D/"scores.json",dict(totals=totals,ledger=ledger,lock=sha(D/"lock.json")))
if __name__=="__main__":
    p=design()
    if sys.argv[1]=="run":run(p)
    grade(p)
