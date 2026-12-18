"""An incremental classroom with serializable proof and bounded parallel trace induction."""
from concurrent.futures import ProcessPoolExecutor
from .compiled_discovery import Engine
from . import discover as d
from .paths import key,require

def induce(engine,rows,budget=5400):
    hits,stats=engine.grow(rows,budget)
    target=tuple(y for x,y in rows)
    found={}
    for values,options in hits.items():
        score,j,path,_=options[0]
        if len(path)<2 or len(set(values))<2 or not all(values):continue
        quality=sum(len(v)/max(1,len(y))for v,y in zip(values,target))/len(target)
        quality+=float(values==target)
        shape=d.template(path)
        if shape not in found or quality>found[shape][0]:found[shape]=(quality,j,path)
    return [(t,*r)for t,r in sorted(found.items(),key=lambda z:(-z[1][0],repr(z[0])))[:25]],stats

def _init():
    global _worker
    _worker=Engine()

def _one(payload):
    name,rows,budget=payload
    return name,induce(_worker,rows,budget)

class Classroom:
    def __init__(self,workers=4):
        require(type(workers)is int and 1<=workers<=4,"Use one to four workers")
        self.pool=None;self.workers=workers
        self.memo={}

    def __enter__(self):
        require(self.pool is None,"Pool already open")
        self.pool=ProcessPoolExecutor(self.workers,initializer=_init)
        return self

    def fit(self,tasks,budget=5400):
        require(self.pool is not None and 1<=budget<=20000,"Expected active classroom and bounded cost")
        pending={};keys={}
        for name,rows in tasks.items():
            require(2<=len(rows)<=4096 and 1<=len(rows[0][0])<=4,"Unsupported task")
            require(all(len(x)==len(rows[0][0])and all(type(s)is str and len(s)<=512 for s in [*x,y])for x,y in rows),"Shape")
            token=key([budget,rows])
            keys[name]=token
            if token not in self.memo:pending[token]=rows
        jobs=sorted(pending,key=lambda t:-len(pending[t]))
        fresh=dict(self.pool.map(_one,[(t,pending[t],budget)for t in jobs]))
        self.memo.update(fresh)
        logs={name:self.memo[k]for name,k in keys.items()}
        # Count each distinct observation table once when computing support.
        evidence={k:name for name,k in reversed(sorted(keys.items()))}
        model=d.consolidate({name:logs[name][0]for name in evidence.values()})
        return model,logs,len(fresh)

    def __exit__(self,kind,value,trace):
        self.pool.shutdown(wait=True,cancel_futures=True)
        self.pool=None
