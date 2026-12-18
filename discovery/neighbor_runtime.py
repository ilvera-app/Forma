"""Fixed measurement design. Does not read the target or adjust probes in response."""
from .fast_experience import Neighborhood,torch
import numpy as np
from forma.paths import require
def ids(x):return (x>0)@(1<<np.arange(x.shape[-1]))
def experiments(x,q,budget=512,random=False,seed=49886):
    require(np.isin(x,[-1,1]).all()and np.isin(q,[-1,1]).all()and x.shape[1]==q.shape[1]==12,"signed readings")
    existing=ids(np.concatenate([x,q]))
    require(len(np.unique(existing))==len(existing),"duplicate")
    require(0<=budget<=4096-len(existing),"budget")
    bits=1<<np.arange(12)
    i,j=np.triu_indices(12,1)
    rng=np.random.default_rng(seed)
    flips=np.r_[bits,rng.permutation(bits[i]^bits[j])]
    near=(ids(q)[None,:]^flips[:,None]).ravel()
    fallback=rng.permutation(4096)
    pool=fallback if random else np.r_[near,fallback]
    # The order is fixed before any sensor reply. Deduplicate and exclude known and target rows.
    mask=np.ones(4096,bool)
    mask[existing]=False
    pool=pool[mask[pool]]
    first=np.unique(pool,return_index=True)[1]
    result=pool[np.sort(first)[:budget]]
    return ((result[:,None]>>np.arange(12))&1)*2-1
def gather(x,z,q):
    b,n,d=x.shape
    c=z.shape[-1]
    ix=ids(x)
    iq=ids(q)
    bits=1<<np.arange(d)
    require(d==12 and not (iq[:,:,None]==ix[:,None,:]).any(),"query exposed")
    table=np.zeros((b,1<<d,c),dtype=np.float32)
    table[np.arange(b)[:,None],ix]=z
    near=iq[:,:,None]^bits
    first=table[np.arange(b)[:,None,None],near]
    pairs=table[np.arange(b)[:,None,None,None],near[:,:,:,None]^bits]
    return torch.from_numpy(first.reshape(-1,d,c)),torch.from_numpy(pairs.reshape(-1,d,d,c))
@torch.no_grad()
def fast(net,x,z,q):
    a,b=gather(x,z,q)
    # Another candidate may be adjacent. Its reading stays zero (missing).
    require(bool((a.abs().sum(1)>0).all()),"no neighboring measurements")
    return net(a,b).reshape(len(x),q.shape[1],z.shape[2])
