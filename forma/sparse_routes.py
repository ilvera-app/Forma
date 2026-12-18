"""Learn which routes to keep using simulated sensor changes, list lengths and joint failures."""
import random,time
from collections import defaultdict,Counter
import numpy as np
from .behavior_index import signatures
from .certified_index import Certified,probe_plan


class Sparse(Certified):
    def __init__(self,archive,prefix,suffix,mode,budget=24):
        if mode=="scan":
            super().__init__(archive,prefix,suffix,mode,budget)
            self.stats["postings"]=0
            return
        start=time.perf_counter_ns()
        self.suffix=probe_plan(archive,prefix,suffix,372891,mode)
        self.mode=mode
        self.archive=archive
        self.prefix=prefix
        self.budget=budget
        n=len(archive)
        states=np.asarray(archive,dtype=np.uint8)
        row=np.arange(n)
        landmarks=[]
        for x in prefix:
            q=np.zeros(n,dtype=np.int32)
            for a in x:q=states[row,q,a]
            landmarks.append(q)
        matrix=np.stack(landmarks,axis=1)
        rng=random.Random(8556901)
        self.catalog=[rng.sample(range(len(prefix)),13)for _ in range(12)]
        keys=[]
        sizes=[]
        for ids in self.catalog:
            codes=[r.tobytes() for r in signatures(matrix,ids)]
            counts=Counter(codes)
            sizes.append([counts[x]for x in codes])
            keys.append(codes)
        if mode=="all":
            keep=np.ones((n,len(keys)),bool)
        elif mode=="arbitrary":
            keep=np.zeros((n,len(keys)),bool)
            keep[:,:2]=True
        else:
            # For each hidden state, simulate the joint observations that could make
            # two otherwise distinct states indistinguishable. These are training coins.
            gen=np.random.default_rng(855622)
            raw=gen.integers(2,size=(n,16,8),dtype=np.uint8)
            fingerprints=np.zeros((n,16,8),dtype=np.uint16)
            for x in self.suffix:
                q=np.broadcast_to(np.arange(16),(n,16))
                for a in x:q=states[row[:,None],q,a]
                fingerprints=(fingerprints<<1)|raw[row[:,None],q]
            # Mark bad pairs in eight imagined readouts, then project onto each route.
            first,second=np.triu_indices(16,1)
            bad=np.zeros((n,16,16),dtype=np.uint8)
            for k in range(8):
                y=fingerprints[:,:,k]
                bad[:,first,second]|=((y[:,first]==y[:,second]).astype(np.uint8)<<k)
            bad|=bad.transpose(0,2,1).copy()
            errors=[]
            i,j=np.triu_indices(13,1)
            for ids in self.catalog:
                v=matrix[:,ids]
                errors.append(np.bitwise_or.reduce(bad[row[:,None],v[:,i],v[:,j]],axis=1))
            risk=np.stack(errors,axis=1)
            price=np.log2(1+np.asarray(sizes).T)
            bits=np.asarray([int(x).bit_count()for x in range(256)])
            primary=np.argmin(price+3*bits[risk],axis=1)
            price[row,primary]=1e6
            backup=np.argmin(price+6*bits[risk&risk[row,primary,None]],axis=1)
            keep=np.zeros_like(risk,dtype=bool)
            keep[row,primary]=True
            keep[row,backup]=True
        self.buckets=[]
        for j,codes in enumerate(keys):
            h=defaultdict(list)
            for i in np.flatnonzero(keep[:,j]):h[codes[i]].append(int(i))
            self.buckets.append(dict(h))
        self.stats=dict(build=time.perf_counter_ns()-start,projections=self.catalog,
                      size=n,suffix=self.suffix,postings=int(keep.sum()),
                      buckets=sum(len(h)for h in self.buckets))
