"""Bayesian model averaging over shared context trees and simple Boolean features.
Neither the number of contexts nor the split order is observed."""
import numpy as np
from itertools import combinations
from functools import lru_cache
from scipy.special import logsumexp,softmax

def features(x):
    x=np.asarray(x,float)
    i,j=np.array(list(combinations(range(x.shape[1]),2))).T
    a,b=x[:,i],x[:,j]
    blocks=[np.ones((len(x),1)),x,a*b,np.concatenate(
        [np.minimum(s*a,t*b)for s in (-1,1)for t in (-1,1)],1)]
    weights=np.concatenate([np.full(p.shape[1],w/p.shape[1]) for w,p in zip([.08,.72,.10,.10],blocks)])
    f=np.concatenate(blocks,1)
    return np.c_[f,-f],np.log(np.tile(weights/2,2))

class Evidence:
    def __init__(self,records=()):
        self.data={}
        self.add(records)
    def add(self,records):
        for x,y in records:self.data[tuple(map(int,x))]=list(map(int,y))
    def export(self):
        return [[list(k),v]for k,v in self.data.items()]
    def predict(self,q):
        # Integrate out each output function, then integrate out the shared
        # context tree. Cache subproblems common to multiple split orders.
        x,z=np.asarray(list(self.data)),np.asarray(list(self.data.values()))
        f,prior=features(x)
        query,_=features(q)
        d=z.shape[1]
        @lru_cache(None)
        def solve(pattern):
            idx=np.array(pattern)
            selected=np.all((idx==0)|(x[:,d:]==idx),1)
            n=int(selected.sum())
            errors=(n-f[selected].T@z[selected])*.5
            logits=prior[:,None]-errors*7.
            logleaf=logsumexp(logits,axis=0).sum()
            leaf=softmax(logits,axis=0)
            free=np.flatnonzero(idx==0)
            if not len(free):return logleaf,leaf,()
            scores=[logleaf+np.log(.6)]
            children=[]
            for col in free:
                sides=[]
                for sign in (-1,1):
                    alt=idx.copy()
                    alt[col]=sign
                    sides.append(tuple(alt))
                scores.append(np.log(.4/len(free))+sum(solve(p)[0]for p in sides))
                children.append((col,sides))
            probs=softmax(scores)
            return logsumexp(scores),leaf*probs[0],tuple(zip(probs[1:],children))
        root=(0,)*(x.shape[1]-d)
        result=np.empty((len(q),d))
        for event in np.unique(q[:,d:],axis=0):
            @lru_cache(None)
            def mixture(pattern):
                _,base,parts=solve(pattern)
                out=base.copy()
                for w,(col,keys) in parts:
                    if w>1e-12:out+=w*mixture(keys[int(event[col]>0)])
                return out
            ids=np.all(q[:,d:]==event,1)
            result[ids]=query[ids]@mixture(root)
        solve.cache_clear()
        return result
