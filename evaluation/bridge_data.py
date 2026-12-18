"""Only the owner runs the hidden process. Starts and events are independently randomized."""
import numpy as np
from evaluation.experience_unseen import transition,NEW
from evaluation.terminal_owner import step,WORLDS
def system(k,z,a):
    if k in NEW:return transition(k,z,a)
    if k in WORLDS:return step(k,z,a)
    if k=="braid":
        return np.stack([z[:,1]^a[:,1],z[:,5]^z[:,0],z[:,3]^a[:,0],z[:,4]^a[:,3],z[:,0]^z[:,2],z[:,0]^a[:,2]],1)
    if k=="carousel":
        return np.where(a[:,0:1],np.roll(z,2,axis=1),z[:,::-1])^a[:,[1,2,3,1,2,3]]
    if k=="odometer":
        v=(z@(1<<np.arange(6))+a@np.array([3,-4,-1,2]))%64
        return (v[:,None]>>np.arange(6)&1)>0
    raise KeyError(k)
def observe(k,ident,x,a):
    p=np.random.default_rng(ident)
    xi,ui=p.permutation(6),p.permutation(4)
    xf=p.integers(2,size=6).astype(bool)
    uf=p.integers(2,size=4).astype(bool)
    z=(x^xf)[:,np.argsort(xi)]
    events=(a^uf)[:,:,np.argsort(ui)]
    for e in events.transpose(1,0,2):z=system(k,z,e)
    return 2.*(z[:,xi]^xf)-1
def train(k,ident,ns,nl):
    rng=np.random.default_rng(ident+311)
    rand=lambda *s:rng.integers(2,size=s).astype(bool)
    tail=rand(1,3,4)
    def make(x,a):return 2.*x-1,2.*a-1,observe(k,ident,x,a)
    return (make(rand(ns,6),np.repeat(tail,ns,0)),
        make(rand(nl,6),np.concatenate([rand(nl,1,4),np.repeat(tail,nl,0)],1)))
def queries(ident,n,t):
    rng=np.random.default_rng(ident+94017+t)
    x=rng.integers(2,size=(n,6)).astype(bool)
    a=rng.integers(2,size=(n,t,4)).astype(bool)
    alt=a.copy()
    alt[np.arange(n),rng.integers(t,size=n),rng.integers(4,size=n)]^=True
    return np.concatenate([x,x]),np.concatenate([a,alt])
