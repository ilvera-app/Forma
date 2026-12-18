"""Goal-directed choice on the sealed transition forecasts, without lookahead access."""
from .long_induction import D,P,HORIZONS,scenario,design
from forma.paths import *
import numpy as np,secrets,sys
OUT=D/"choices"

def plan():
    f=OUT/"design.json"
    files={s:sha(Path(__file__).parent/s)for s in ["long_choice.py","long_induction.py"]}
    if not f.exists():
        seal(f,dict(files=files,seed=secrets.randbits(51),jobs=sha(D/"design.json"),
            criterion="64 starts per world. Eight candidate event sequences per start. For every endpoint reached by a unique sequence, choose the sequence predicted closest to that target. Independent deterministic random tie breaking. Report eligibility."))
    p=read(f)
    require(p["files"]==files and p["jobs"]==sha(D/"design.json"),"changed")
    return p
def run(p):
    require(read(D/"lock.json")==dict(pin=sha(D/"pin.json"),outputs=sha(P/"predictions.json")),"lock")
    inputs=read(P/"predictions.json")
    ledger=[]
    count=np.asarray([int(i).bit_count()for i in range(256)])
    for i,(job,pred)in enumerate(zip(design()["jobs"],inputs,strict=True)):
        rng=np.random.default_rng(p["seed"]+i)
        obs,_,grid,step=scenario(*job)
        valid=~(grid[:,None,:]==obs[None,:,:]).all(-1).any(1)
        available=np.flatnonzero(valid.reshape(-1,8).all(1))
        start=rng.choice(available,64,replace=False)
        tables={name:np.asarray(t)for name,t in pred.items()}
        tables["persistence"]=np.arange(2048)//8
        current={name:np.tile(start[:,None],(1,8))for name in tables}
        truth=np.tile(start[:,None],(1,8))
        actual=(step(grid)>0)@(1<<np.arange(8))
        for t in range(1,129):
            event=np.stack([rng.permutation(8)for _ in start])
            for name in current:current[name]=tables[name][8*current[name]+event]
            truth=actual[8*truth+event]
            if t not in HORIZONS:continue
            allowed=(truth[:,:,None]==truth[:,None,:]).sum(2)==1
            tie=rng.random((64,8,8))*.5
            hits={}
            for name,forecast in current.items():
                distance=count[truth[:,:,None]^forecast[:,None,:]]
                chosen=np.argmin(distance+tie,axis=2)
                hits[name]=int(((chosen==np.arange(8))&allowed).sum())
            ledger.append(dict(family=job[0],horizon=t,eligible=int(allowed.sum()),hits=hits))
    totals={}
    for t in HORIZONS:
        rows=[r for r in ledger if r["horizon"]==t]
        totals[t]=dict(possible=512*len(rows),eligible=sum(r["eligible"]for r in rows),
               hits={k:sum(r["hits"][k]for r in rows)for k in rows[0]["hits"]})
        print(t,totals[t])
    seal(OUT/"scores.json",dict(ledger=ledger,totals=totals,protocol=sha(OUT/"design.json"),lock=sha(D/"lock.json")))
if __name__=="__main__":
    p=plan()
    if sys.argv[1]!="design":run(p)
