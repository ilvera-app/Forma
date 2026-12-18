"""Privileged scratch comparator knows the mathematical class of the teacher."""
from itertools import product,combinations
import numpy as np


def library():
    def options(n):
        return [v for v in product(range(n),repeat=4) if next((i for i in v if i),0)==1]
    result=[]
    for factors in [(2,),(3,),(5,),(2,3),(2,5),(3,5),(2,3,5)]:
        w=1
        for n in factors:w*=n
        # Chinese remainder coordinates place every tuple on a single cycle.
        terms=[[[(x*(w//m))%w for x in v] for v in options(m)]for m in factors]
        arr=np.array(list(product(*terms)),dtype=np.int16).sum(1)%w
        result.append((w,arr.astype(np.int16)))
    return result


def scratch(groups,evidence):
    x=np.array(list(evidence),dtype=np.int16).T
    y=np.array(list(evidence.values()),dtype=np.uint8)
    tested=0
    for m,columns in groups:
        tested+=len(columns)
        candidates=columns
        for start in range(0,len(y),32):
            z=(candidates@x[:,start:start+32])%m
            rows=np.arange(len(candidates))[:,None]
            labels=np.full((len(candidates),m),2,dtype=np.uint8)
            labels[rows,z]=y[start:start+32]
            candidates=candidates[(labels[rows,z]==y[start:start+32]).all(1)]
            if not len(candidates):break
        for weights in candidates:
            z=weights@x%m
            output=np.full(m,2,dtype=np.uint8)
            output[z]=y
            if (output[z]==y).all() and (output!=2).all():
                delta=[((weights+q)%m).tolist() for q in range(m)]
                return dict(code=dict(delta=delta,output=output.tolist()),tested=tested)
    return dict(code=None,tested=tested)
