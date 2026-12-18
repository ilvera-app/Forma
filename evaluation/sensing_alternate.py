"""Evaluator only, same alternate mechanisms as relation_trial."""
from .shared_world import bits
import numpy as np
def alternate(domain,x,rng):
    if domain=="program":
        def operate(row):
            a=list(row[:8])
            lo,hi=int(row[8]*2),int(5+row[9]*2)
            v=a[lo:hi]
            if row[10]:v=v[1::2]+v[::2]
            if row[11]:v=v[::-1]
            return a[:lo]+v+a[hi:]
        z=np.array([operate(a)for a in x])
    elif domain=="arithmetic":
        a,b,c=(x.reshape(-1,3,4)@(1<<np.arange(4))).T
        z=bits((a+b*c)%256,8)
    elif domain=="spatial":
        def move(row):
            v=row[:8].reshape(2,2,2)
            for i,j in enumerate([0,2,1]):
                if row[8+i]:v=np.rot90(v,axes=(j,(j+1)%3))
            return (v.T if row[11]else v).ravel()
        z=np.stack([move(a)for a in x])
    elif domain=="sequence":
        state=np.zeros((len(x),4),int)
        counts=np.zeros_like(state)
        for t in range(0,12,2):
            idx=x[:,t]*2+x[:,t+1]
            counts[np.arange(len(x)),idx]+=1
            state=np.roll(state,1,1)
            state[:,0]=counts[np.arange(len(x)),idx]>1
        z=np.c_[state,counts>0]
    else:
        z=x[:,:8].copy()
        for i in range(8):
            if i>=2:z[:,i]=np.where(z[:,i-1],z[:,i],z[:,i-2])
            z[:,i]^=x[:,8+i%4]
    return z
