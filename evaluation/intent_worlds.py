"""Independent owner. Each decision has a baseline and a one-factor intervention."""
import numpy as np
from functools import lru_cache

def workflow(name,a):
    # Fictional household and business policies, expressed as executable constraints.
    # No rule text, input ordering or outcome of a query goes to the learner.
    p,q,r,s,t,u,v,w=a[:8]
    if name=="delivery":
        # At home or permitted locker. Chilled goods need a cooled locker.
        return (p|(q&(~r|s)))&~t
    if name=="booking":
        # Remote bookings can proceed when a venue is unavailable.
        return (p&q&~r)|(s&t)
    if name=="power":
        # Two alternative paths for a household load, each requiring an enable signal.
        return (p&q)|(r&s)
    if name=="stock":
        # Can we fill an order after deliveries, reservations and returns?
        return (p.astype(int)*2+q+r+s)>=1+t.astype(int)+u+v
    if name=="route":
        # Route via one of two interchanges, each shared with another route.
        return (p&((q&r)|s))|(t&u&(v|w))
    if name=="shift":
        return np.where(p,q&~r,(s|t)&u)
    if name=="toggle":return p^q^r
    raise KeyError(name)

def problem(name,seed):
    rng=np.random.default_rng(seed)
    d=12
    # Change one relevant or irrelevant factor. No duplicate context/query rows.
    flip=int(rng.integers(8))
    ids=rng.choice(1<<(d-1),40,replace=False)
    left=((ids[:,None]>>np.arange(d-1))&1).astype(bool)
    a=np.insert(left,flip,rng.integers(2,size=len(left)),axis=1)
    right=a[-8:].copy()
    right[:,flip]=~right[:,flip]
    base=np.vstack([a,right])
    goal=workflow(name,base.T)
    # Competing implementation with swapped inputs and a conditional defect.
    broken=workflow(name,base[:,rng.permutation(d)].T)^base[:,10]
    visible=base[:,rng.permutation(d)]^rng.integers(2,size=d).astype(bool)
    sign=lambda x:np.asarray(x,dtype=np.float32)*2-1
    x,o,y=map(sign,[visible,broken,goal])
    return (x[:32],o[:32],y[:32],x[32:]),(y[32:],o[32:])

@lru_cache(maxsize=1)
def digits():
    from sklearn.datasets import load_digits
    ds=load_digits()
    # Coarsen to binary sensor readings. Real handwritten examples, artificial user goal.
    x=ds.images.reshape(-1,4,2,4,2).mean((2,4))>=6
    return x,ds.target

def vision(seed):
    rng=np.random.default_rng(seed)
    x,y=digits()
    a,b=rng.choice(10,2,replace=False)
    # Disjoint halves and no exact duplicates after sensor compression across the split.
    def take(label,lo,hi,n):
        return rng.choice(np.flatnonzero(y[lo:hi]==label)+lo,n,replace=False)
    train=rng.permutation(np.r_[take(a,0,890,16),take(b,0,890,16)])
    ids=np.arange(890,len(y))
    ids=ids[np.isin(y[ids],[a,b])]
    ids=ids[~(x[ids,None]==x[train]).all(2).any(1)]
    test=rng.choice(ids,16,replace=False)
    v=x[:,rng.permutation(x.shape[1])].astype(np.float32)*2-1
    # Independent faulty device using a single pixel. Its outputs do not specify user preference.
    o=v[:,0]
    z=(y==a).astype(np.float32)*2-1
    return (v[train],o[train],z[train],v[test]),(z[test],o[test])
