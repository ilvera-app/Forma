"""Independent non-text worlds. Test code is separate from PyTorch and training generators."""
import numpy as np
from itertools import product

INPUT=np.array(list(product([-1,1],repeat=12)),dtype=float)
def episode(kind,seed):
    r=np.random.default_rng(seed)
    x=INPUT[r.choice(len(INPUT),96,replace=False)]
    a=x[:,r.permutation(12)]*r.choice([-1,1],size=12)
    if kind=="carry":
        left,right=[((v>0)@(1<<np.arange(6)))for v in [a[:,:6],a[:,6:]]]
        value=left+right
        y=np.column_stack([((value>>i)&1)*2-1 for i in range(7)]+[(left>right)*2-1])
    elif kind=="circuit":
        y=[]
        for _ in range(8):
            b,c,d,e,f,g=a[:,r.choice(12,6,replace=False)].T
            y.append(np.where(b>0,np.maximum(c,np.minimum(d,e)),np.minimum(f,np.maximum(c,g))))
        y=np.stack(y,axis=1)
    elif kind=="spatial":
        # Eight overlapping, shifted neighborhoods on a ring.
        y=np.stack([np.sign(sum(np.roll(a,j,axis=1)[:,i]for j in (-3,-1,0,1,3)))for i in range(8)],axis=1)
    elif kind=="random":
        y=r.choice([-1,1],size=(len(a),8))
    else:raise ValueError(kind)
    y=y[:,r.permutation(8)]*r.choice([-1,1],size=8)
    # A preference conditional on one property and a distinct preservation
    # condition. The agent sees examples, never the rule or source indices.
    p,q,s,t,u,v,w,z=(y[:,r.permutation(8)]*r.choice([-1,1],size=8)).T
    want=np.where(p>0,q,np.sign(q+s+t))
    guard=np.sign(u+v+w)
    return x,y.astype(float),np.column_stack([want,guard]).astype(float)

def group(kind,seeds):
    return [np.stack(s)for s in zip(*(episode(kind,seed)for seed in seeds))]
