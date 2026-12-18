"""Version 1 owner. Only the evaluator sees the five mechanisms."""
import numpy as np
from collections import deque

DOMAINS=("program","arithmetic","spatial","sequence","intervention")

def bits(v,n):
    return ((v[:,None]>>np.arange(n))&1).astype(int)

def number(x):
    return x@(1<<np.arange(x.shape[1]))

def execute(domain,x,rng):
    if domain=="program":
        # Ordinary Python list operations parameterized by hidden argument order.
        indices=rng.permutation(4)
        outputs=[]
        for row in x:
            items=list(row[:8])
            a,b,c,d=row[8+indices]
            if a:items.reverse()
            if b:items[::2],items[1::2]=items[1::2],items[::2]
            if c:items.insert(0,items.pop())
            if d:items[-4:]=sorted(items[-4:])
            outputs.append(items)
        return np.array(outputs)
    if domain=="arithmetic":
        a,b=number(x[:,:6]),number(x[:,6:])
        u=[a+b,a-b,a*b,(a+1)*(b+1)][int(rng.integers(4))]
        return bits(u%256,8)
    if domain=="spatial":
        # Transform a 2-by-4 occupancy map.
        z=x[:,:8].reshape(-1,2,4)
        for j in rng.permutation(4):
            t=[z[:,::-1],z[:,:,::-1],np.roll(z,1,2),np.roll(z,2,2)][j]
            z=np.where(x[:,8+j,None,None],t,z)
        return z.reshape(-1,8)
    if domain=="sequence":
        # Four events, each represented by three bits.
        perm=rng.permutation(4)
        initial=rng.integers(2,size=8)
        out=[]
        for row in x:
            q=deque(initial,maxlen=8)
            for a,b,v in row.reshape(4,3):
                op=perm[a*2+b]
                if op==0:q.append(v)
                elif op==1:q.appendleft(v)
                elif op==2:q.rotate(1 if v else -1)
                elif v:q.reverse()
            out.append(list(q))
        return np.asarray(out)
    if domain=="intervention":
        # A forced variable replaces its usual cause. Descendants see the change.
        index=number(x[:,8:11])
        z=x[:,:8].copy()
        for i in range(8):
            if i:
                j=int(rng.integers(i))
                z[:,i]=[np.maximum,np.minimum,np.bitwise_xor][int(rng.integers(3))](z[:,i],z[:,j])
            z[:,i]=np.where(index==i,x[:,11],z[:,i])
        return z
    raise ValueError(domain)

def case(domain,seed):
    rng=np.random.default_rng(seed)
    x=bits(rng.choice(4096,256,replace=False),12)
    z=execute(domain,x,rng)
    # Two hidden requirements on consequences. No intent words or goal IDs.
    for _ in range(500):
        v=z[:,rng.permutation(8)]^rng.integers(2,size=8)
        r=np.c_[v[:,:3].sum(1)>=2,np.where(v[:,3]>0,v[:,4],v[:,5])].astype(int)
        ok=r.all(1)
        if ok[:32].sum()<2 or min(r[:32].sum(0))<4 or max(r[:32].sum(0))>28:continue
        pos=np.flatnonzero(ok[32:])+32
        neg=np.flatnonzero(~ok[32:])+32
        if not len(pos) or len(neg)<7:continue
        ids=rng.permutation(np.r_[rng.choice(pos),rng.choice(neg,7,replace=False)])
        # Mask sensor order to prevent reliance on fixed coordinate identities.
        u=x[:,rng.permutation(12)]*2-1
        w=z[:,rng.permutation(8)]*2-1
        return (u[:32],w[:32],2*r[:32]-1,u[ids]),(w[ids],r[ids])
    raise ValueError("could not construct observable judgments")
