"""Learn arbitrary finite relations on minimal observed input subsets, backing off on ambiguity."""
import numpy as np
from itertools import combinations
from discovery.law_memory import Evidence

class Relational(Evidence):
    def predict(self,q):
        baseline=super().predict(q)
        x,z=np.asarray(list(self.data)),np.asarray(list(self.data.values()))
        y=(z>0).astype(int)
        remaining=set(range(y.shape[1]))
        for width in range(1,x.shape[1]+1):
            # Require repeated evidence across the full domain.
            if len(x)<6*2**width or not remaining:break
            sets=np.asarray(list(combinations(range(x.shape[1]),width)))
            buckets=2**width
            index=(x[:,sets]>0)@(1<<np.arange(width))
            offset=buckets*np.arange(len(sets))
            packed=(index+offset).ravel()
            counts=np.bincount(packed,minlength=buckets*len(sets)).reshape(len(sets),-1)
            for col in list(remaining):
                sums=np.bincount(packed,weights=np.repeat(y[:,col],len(sets)),minlength=counts.size).reshape(counts.shape)
                ids=np.flatnonzero(((counts>=2)&((sums==0)|(sums==counts))).all(1))
                if not len(ids):continue
                votes=[]
                for i in ids:
                    readout=(q[:,sets[i]]>0)@(1<<np.arange(width))
                    votes.append(2*(sums[i,readout]>0)-1)
                avg=np.mean(votes,0)
                certain=np.abs(avg)==1
                baseline[certain,col]=avg[certain]
                remaining.remove(col)
        return baseline
