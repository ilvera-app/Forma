"""Public interface exposes a start, an event stream, and just its final result."""
from .coupled_owner import transition,WORLDS
import numpy as np
WORLDS=WORLDS+("relay","checkout","reservoir")
def step(name,z,a):
    u,v,w,t=a.T
    i,j,k,l,m,n=z.T
    if name=="relay":return np.stack([u,i^v,j^w,k^t,l,m],1)
    if name=="checkout":return np.stack([u,i&v,j|w,k&~t,l|(m&~u),m&~n],1)
    if name=="reservoir":
        fill=z.sum(1)+u.astype(int)+v-w-t
        return fill[:,None]>np.arange(6)
    return transition(name,z,a)
def draw(name,identity,seed,n,length,paired=False):
    rng=np.random.default_rng(seed)
    p=np.random.default_rng(identity)
    a=p.permutation(6)
    b=p.permutation(4)
    flip=p.integers(2,size=6).astype(bool)
    mask=p.integers(2,size=4).astype(bool)
    initial=rng.integers(2,size=(n,6)).astype(bool)
    events=rng.integers(2,size=(n,length,4)).astype(bool)
    if paired:
        alt=events.copy()
        alt[np.arange(n),rng.integers(length,size=n),rng.integers(4,size=n)]^=True
        events=np.concatenate([events,alt])
        initial=np.concatenate([initial,initial])
    end=initial.copy()
    for event in events.transpose(1,0,2):end=step(name,end,event)
    return (2.*(initial[:,a]^flip)-1,2.*(events[:,:,b]^mask)-1),2.*(end[:,a]^flip)-1
