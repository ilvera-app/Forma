from scale import *
from functools import lru_cache

@lru_cache(None)
def steps(n):
    a=np.arange(n)
    pairs=np.array([(i,j) for i in range(6) for j in range(i+1,n)])
    out=np.tile(a,(len(pairs),1))
    out[np.arange(len(out)),pairs[:,0]]=pairs[:,1]
    out[np.arange(len(out)),pairs[:,1]]=pairs[:,0]
    return out[:,:6]
def expand(seed,n):
    ext=seed
    if n>6:
        used=np.zeros((len(seed),n),bool)
        np.put_along_axis(used,seed,True,axis=1)
        ext=np.c_[seed,np.where(~used)[1].reshape(len(seed),-1)]
    return ext[:,steps(n)].reshape(-1,6)
def beam(fun,x,y,fn,init,rng):
    n=x.shape[1];powers=n**np.arange(6)
    best=np.empty((0,6),int);cost=np.empty(0);sign=np.empty(0)
    seen=np.empty(0,int)
    nextset=np.vstack([init,expand(init,n)])
    for step in range(5):
        ids,idx=np.unique(nextset@powers,return_index=True)
        novel=~np.isin(ids,seen,assume_unique=True,kind='sort')
        if not novel.any():break
        seen=np.concatenate([seen,ids[novel]])
        fresh=nextset[idx[novel]]
        err,flip=match(fun,x,y,fresh,fn)
        cost=np.r_[cost,err];sign=np.r_[sign,flip]
        best=np.vstack([best,fresh])
        if cost.min()==0:break
        # Revisit close hypotheses and try alternate assignments together.
        order=np.lexsort((rng.random(len(cost)),cost))
        parents=best[order[:12]]
        nextset=np.vstack([expand(parents,n),rng.random((24,n)).argsort(1)[:,:6]])
    j=int(cost.argmin())
    return best[j],int(sign[j]),len(cost),cost[j]
def main():
    S=source_bank(6);model=dict(np.load(B/'metric.npz'));lib=library(6)
    baseline=json.loads((B/'scale.json').read_text())
    out=[]
    for n in (6,8,10):
        for seed in [142,219]:
            r=np.random.default_rng(seed+n)
            for i,fun in enumerate(lib):
                p=r.permutation(n)[:6];flip=int(r.integers(2))
                x=draws(r,32,n);q=draws(r,512,n)
                y=oracle(fun,x[:,p])^flip
                target=oracle(fun,q[:,p])^flip
                # Replay the original stream, including its two control draws.
                r.random((2,n));r.random((2+2*len(steps(n)),n))
                for label in ('refine','random-init','simple-init'):
                    fn=Kernel();rng=np.random.default_rng(9001+i+seed)
                    start=time.perf_counter()
                    init=rng.random((2,n)).argsort(1)[:,:6] if label=='random-init' else align(S[i:i+1],moments(x,y[None,:])[0],model if label=='refine' else None)[:,0]
                    j,inv,count,miss=beam(fun,x,y,fn,init,rng)
                    elapsed=time.perf_counter()-start
                    assert min(np.sum((oracle(fun,x[:,j])^inv)!=y),32)==miss
                    loss=((oracle(fun,q[:,j])^inv)!=target).mean()
                    out.append([n,seed,i,label,int(count),elapsed,float(loss),int(miss)])
        for label in ('refine','random-init','simple-init'):
            a=np.array([v[4:] for v in out if v[0]==n and v[3]==label])
            print(n,label,'mean tested, ms, error, perfect',round(a[:,0].mean(),2),round(a[:,1].mean()*1000,3),round(a[:,2].mean(),5),sum(a[:,2]==0))
        def loss(label):return np.array([v[6] for v in baseline+out if v[0]==n and v[3]==label]).reshape(2,-1).mean(0)
        for label in ('random-init','simple-init','exhaustive'):
            d=loss('refine')-loss(label)
            print('refine minus',label,np.quantile(np.random.default_rng(923).choice(d,(5000,len(d))).mean(1),[.025,.975]))
    (B/'refine.json').write_text(json.dumps(out))
if __name__=='__main__':
    with threadpool_limits(limits=1):main()
