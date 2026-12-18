"""Learn from raw demonstrations only. Split recipes by behavior before student search."""
import random,json
from collections import Counter
import numpy as np
from forma import procedures as p,procedure_memory as mem
from forma.paths import *
from . import relation_data as env

OUT=mem.ROOT


def signature(recipe):
    return key([env.measure_all(recipe,n,env.inputs(n,24,51166+n)) for n in (5,7)])


def training():
    rng=random.Random(310789)
    pool=list(__import__("itertools").product(range(18),repeat=2))
    rng.shuffle(pool)
    seen=set()
    for recipe in [(i,)for i in range(18)]+pool:
        sig=signature(recipe)
        if sig in seen:continue
        seen.add(sig)
        yield recipe,sig
        if len(seen)>=78:return


def fit(rows,labels,shuffle=False):
    """Beam search for a new small scoring program over paired behavior statistics."""
    rng=np.random.default_rng(413)
    feats=np.array(rows)
    gains=np.array(labels,dtype=float)
    if shuffle:
        for v in gains:rng.shuffle(v)
    y=gains.clip(-5,5)
    X=feats.reshape(-1,feats.shape[-1]).T
    target=y.ravel()
    target-=target.mean()
    target/=np.linalg.norm(target)+1e-10
    seen=set()
    bank=[]
    def rank(expr,arr,cost):
        vals=arr-arr.mean()
        norm=np.linalg.norm(vals)
        if norm<1e-8:return
        vals/=norm
        h=hash(np.round(vals,5).tobytes())
        if h in seen:return
        seen.add(h)
        bank.append((float(vals@target)-.001*cost,cost,expr,arr))
    for j,row in enumerate(X):rank(j,row,1)
    for stage in range(4):
        parents=sorted(bank,key=lambda t:-t[0])[:28]
        for _,cost,expr,arr in parents:
            for j,right in enumerate(X):
                for op,vec in (("+",arr+right),("-",arr-right),("*",arr*right),
                               ("min",np.minimum(arr,right)),("max",np.maximum(arr,right))):
                    rank((op,expr,j),vec,cost+1)
                rank(("-",j,expr),right-arr,cost+1)
    best=None
    for _,cost,expr,arr in sorted(bank,key=lambda v:-v[0])[:100]:
        a=arr.reshape(y.shape)
        order=(-a).argsort(axis=1)
        for capacity in (1,2,3,5,8):
            idx=order[:,:capacity]
            for threshold in np.quantile(arr,[.15,.35,.55,.7,.8,.93]):
                kept=np.take_along_axis(a,idx,axis=1)>threshold
                usefulness=np.take_along_axis(gains,idx,axis=1)
                utility=(np.maximum(0,np.where(kept,usefulness,0).max(axis=1))-.14*kept.sum(axis=1)).mean()-.002*cost
                if best is None or utility>best["utility"]:
                    best=dict(expression=expr,capacity=capacity,threshold=float(threshold),
                              utility=float(utility),candidates=len(seen))
    return best


def main():
    library=[]
    traces=[]
    costs=[]
    features=[]
    direct=0
    tasks=list(training())
    def evaluate(program,truth):
        return p.execute(program,7,check)==truth
    for i,(recipe,sig) in enumerate(tasks):
        x=env.inputs(5,24,30061+i)
        y=env.measure_all(recipe,5,x)
        pairs=list(zip(x,y))
        check=env.inputs(7,14,850114+i)
        truth=env.measure_all(recipe,7,check)
        if len(recipe)==1:
            k=p.search(5,pairs,limit=18000)
            success=evaluate(k["program"],truth)
            if success and p.size(k["program"])>=3:library.append(k["program"])
            direct+=int(success)
            traces.append(dict(signature=sig,solved=success,tried=k["tried"],program=k["program"]))
        else:
            def price(lib):
                k=p.search(5,pairs,lib,limit=1650)
                return k["tried"] if evaluate(k["program"],truth) else 3300
            base=price([])
            gains=[float(np.log2(base/price([skill]))) for skill in library]
            features.append(mem.descriptors(5,pairs,library))
            costs.append(gains)
            traces.append(dict(signature=sig,gains=gains))
    require(all(v is not None for matrix in features for v in matrix),"Unstable training skills")
    result=dict(script=sha(__file__),language=sha(p.__file__),library=library,examples=traces,
                 learned=fit(features,costs),shuffle=fit(features,costs,True))
    seal(mem.WEIGHTS,result)
    print("solved",direct,"library",len(library),"gate",result["learned"],result["shuffle"])

if __name__=="__main__":main()
