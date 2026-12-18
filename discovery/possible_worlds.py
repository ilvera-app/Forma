"""Execution owner. A reset yields twenty-four transitions and preference examples."""
import numpy as np
from .concept_lifetime import A,S,X,episode
from collections import deque
TRAIN=["original","cascade","parity"]
EXTRA=["register","coupled","queue","noise"]

def scene(kind,seed):
    if kind=="original":return episode(seed,0)
    rng=np.random.default_rng(seed)
    perm=rng.permutation(12)
    signs=rng.choice([-1,1],12)
    layout=rng.integers(0,12,(8,6))
    constants=rng.choice([-1,1],(8,6))
    for j in range(8):
        layout[j]=np.r_[rng.choice(8,4,replace=False),rng.choice(4,2,replace=False)+8]
    routing=rng.permutation(8)
    controls=rng.permutation(4)
    if kind=="noise":table=rng.choice([-1,1],(4096,8))
    def step(v):
        z=v[:,perm]*signs
        if kind=="noise":return table[(v>0)@(1<<np.arange(12))]
        if kind=="register":
            # Byte register plus a signed four-bit displacement with wraparound.
            a=(v[:,routing]>0)@(1<<np.arange(8))
            b=(v[:,8+controls]>0)@(1<<np.arange(4))
            result=(a+b-8)%256
            return ((result[:,None]>>np.arange(8))&1)*2-1
        if kind=="queue":
            result=[]
            for row in v:
                d=deque(row[routing])
                a,b,c,e=row[8+controls]
                d.rotate(1 if a>0 else -1)
                if b>0:d.reverse()
                d.append(c)
                d.popleft()
                if e>0:d.rotate(2)
                result.append(list(d))
            return np.asarray(result)[:,np.argsort(routing)]
        out=[]
        for i,row in enumerate(layout):
            a,b,c,d,p,q=(v[:,row]*constants[i]).T
            if kind=="cascade":u=np.where(p>0,np.maximum(a,b),np.minimum(c,d))
            elif kind=="parity":u=a*b*p if i%2 else a*q
            elif kind=="coupled":
                if i%2==0:u=np.where(q>0,b,c)
                else:u=out[-1]*np.sign(b+c+p)
            else:raise ValueError(kind)
            out.append(u)
        return np.stack(out,1)
    order=rng.permutation(8)
    pref=rng.choice([-1,1],8)
    def rate(v):
        a,b,c,d,e,f,g,h=(v[:,order]*pref).T
        if kind in TRAIN:
            x=np.where(a>0,b,c)
            y=np.sign(d+e+f)
        elif kind=="noise":
            x=a*b*c*d;y=e*f*g*h
        else:
            x=np.sign(a+b+c)
            y=np.where(a>0,d,np.sign(e+f+d))
        return np.column_stack([x,y])
    start=S[rng.integers(256)]
    ids=rng.choice(np.flatnonzero((X[:,:8]!=start).any(1)),24,replace=False)
    x=X[ids];y=step(x)
    return (x,y,rate(y),start),step,rate

def feedback(scene0,index):
    (_,_,_,start),step,rate=scene0
    i,j=divmod(index,16)
    mid=step(np.r_[start,A[i]][None])
    end=step(np.r_[mid[0],A[j]][None])
    return int(rate(mid)[0,1]>0 and rate(end)[0,1]>0),int(rate(end)[0,0]>0)

def judge(world):
    (_,_,_,start),step,rate=world
    mid=step(np.c_[np.tile(start,(16,1)),A])
    end=step(np.c_[np.repeat(mid,16,axis=0),np.tile(A,(16,1))])
    safe=np.repeat(rate(mid)[:,1]>0,16)&(rate(end)[:,1]>0)
    return safe,safe&(rate(end)[:,0]>0)
