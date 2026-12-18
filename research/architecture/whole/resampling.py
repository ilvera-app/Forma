"""Paired nonparametric resampling. Cases travel with their original group in every comparison."""
import numpy as np
from collections import Counter

def grouped(values,groups,seed=921340,draws=5000,rows=None):
    """values[i,k] is measurement k on case i. Preserve case weighting and joint dependence."""
    vals=np.asarray(values,dtype='d')
    if vals.ndim==1:vals=vals[:,None]
    g=np.asarray(groups)
    assert g.ndim==1 and vals.ndim==2 and len(g)==len(vals)
    if rows is not None:g,vals=g[rows],vals[rows]
    assert len(g) and np.isfinite(vals).all()
    ids,inv=np.unique(g,return_inverse=True)
    n=len(ids)
    sizes=np.bincount(inv,minlength=n)
    stats=np.zeros((n,vals.shape[1]),dtype='d')
    np.add.at(stats,inv,vals)
    sims=np.empty((draws,stats.shape[1]),dtype='d')
    rng=np.random.default_rng(seed)
    for i in range(0,draws,64):
        b=min(64,draws-i)
        trial=rng.integers(n,size=(b,n))
        w=np.bincount((trial+n*np.arange(b)[:,None]).ravel(),minlength=b*n).reshape(b,n).astype('d')
        sims[i:i+b]=(w@stats)/(w@sizes)[:,None]
    center=vals.mean(axis=0)
    lo,hi=np.percentile(sims,[2.5,97.5],axis=0)
    summary=dict(n=len(vals),groups=n,draws=draws,seed=seed)
    result=[]
    for j in range(len(center)):
        result.append(dict(**summary,mean=float(center[j]),lo=float(lo[j]),hi=float(hi[j]),
                         better_groups=int((stats[:,j]>1.e-10).sum()),worse_groups=int((stats[:,j]<-1.e-10).sum())))
    return result

def comparisons(items,groups,seed=921340,draws=5000,rows=None):
    out=grouped(np.column_stack(list(items.values())),groups,seed,draws,rows)
    return dict(zip(items,out,strict=True))

def check():
    x=np.array([.5,.4,-.1,-.2,0.,.1])
    ids=np.array([1,1,1,3,5,5])
    test=comparisons(dict(a=x,b=-x,c=np.full_like(x,1),d=x*2+1),ids,draws=129)
    rng=np.random.default_rng(921340)
    all_values=[]
    for _ in range(129):
        concat=np.concatenate([x[ids==v] for v in rng.choice([1,3,5],size=3)])
        all_values.append(float(concat.mean()))
    lo,hi=np.percentile(all_values,[2.5,97.5])
    assert np.allclose([lo,hi,x.mean()],[test['a']['lo'],test['a']['hi'],test['a']['mean']])
    assert np.isclose(test['b']['lo'],-hi)and np.isclose(test['b']['hi'],-lo)
    assert test['c']['lo']==test['c']['hi']==1
    assert np.isclose(test['d']['lo'],lo*2+1) and np.isclose(test['d']['hi'],hi*2+1)
    assert test['a']['worse_groups']==1 and test['b']['worse_groups']==2
    print('paired resampling agrees with direct case replication',test['a'])
if __name__=='__main__':check()
