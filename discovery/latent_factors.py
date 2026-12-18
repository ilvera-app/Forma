"""Induce an integer coordinate system and a low-rank polynomial from anonymous bit planes.
No field boundaries, signedness metadata, or channel order. All proposed laws must replay."""
import numpy as np
from functools import lru_cache

def word_law(x,z,q,limit=96):
    # At significance j an increment of 2**j changes the product bit by
    # (delta_left * right + delta_right * left) mod 2. Intersect the two
    # banks of signatures instead of enumerating all permutations of fields.
    n,d=x.shape
    h=z.shape[1]
    if n<20 or h>24:return None
    data=(np.vstack([x,q])>0).T.astype(np.int64)
    values=np.vstack([data,np.zeros((1,n+len(q)),dtype=np.int64)])
    def pack(a):
        return int.from_bytes(np.packbits(a[:n]&1).tobytes(),"big")
    allbits=pack(np.ones(n,dtype=int))
    inputs=[pack(v)for v in values]
    labels=[pack(v)for v in (z.T>0).astype(int)]
    # Starting with genuinely interacting factors avoids the singular
    # representation in which an unused factor can absorb all remaining bits.
    pool=[]
    for i in range(d):
        for j in range(i):
            for a in range(2):
                for b in range(2):
                    u=inputs[i]^(allbits if a else 0)
                    v=inputs[j]^(allbits if b else 0)
                    for k in range(d+1):
                        if k in (i,j):continue
                        for r,t in enumerate(labels):
                            diff=t^(u&v)^inputs[k]
                            if diff not in (0,allbits):continue
                            f=values[i]+a
                            g=values[j]+b
                            add=values[k]+int(bool(diff))
                            pool.append((f,g,add,(r,),frozenset([i,j,k]),u,v))
    if not pool:return None
    zero=d
    for bit in range(1,h):
        new=[]
        for f,g,add,order,used,u,v in pool[:limit]:
            available=[j for j in range(d)if j not in used]+[zero]
            low=pack((f*g+add)>>bit)
            # Build all feasible updates of the first factor and the residual.
            table={}
            for i in available:
                for k in available:
                    if i==k!=zero:continue
                    sig=low^(inputs[i]&v)^inputs[k]
                    for a in range(2):
                        table.setdefault(sig^(v if a else 0),[]).append((i,k,a))
            for r,t in enumerate(labels):
                if r in order:continue
                for j in available:
                    sig=t^(inputs[j]&u)
                    for b in range(2):
                        target=sig^(u if b else 0)
                        for c in range(2):
                            for i,k,a in table.get(target^(allbits if c else 0),()):
                                if j!=zero and j in (i,k):continue
                                new.append((f+((values[i]+a)<<bit),g+((values[j]+b)<<bit),
                                     add+((values[k]+c)<<bit),order+(r,),used.union((i,j,k)),u,v))
        if not new:return None
        # Keep distinct partial functions with a bounded frontier.
        pool=new[:limit]
    outputs=[]
    for f,g,add,order,*_ in pool:
        pred=((f*g+add)[:,None]>>np.argsort(order))&1
        if np.array_equal(pred[:n],z>0):outputs.append(pred[n:]*2.-1)
    if not outputs:return None
    return np.mean(outputs,axis=0),len(outputs)
