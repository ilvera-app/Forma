"""Synthetic memory layout probe. NumPy only. Costs exclude learning and all model inference."""
import os
for key in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"):
    os.environ[key]="1"
import numpy as np
from time import perf_counter
from statistics import median
n=1_000_000
rng=np.random.default_rng(42)
# Each consumer refers to eight earlier entries. Link direction makes a DAG.
refs=(rng.random((n,8))*np.arange(n)[:,None]).astype(np.int32)
refs[0,:]=0
flat=refs.ravel()
t=perf_counter()
owners=(np.argsort(flat,kind='stable')//8).astype(np.int32)
end=np.cumsum(np.bincount(flat,minlength=n),dtype=np.int32)
print("reverse index build ms", round((perf_counter()-t)*1e3,2))
print("arrays bytes",refs.nbytes,owners.nbytes,end.nbytes)
def lookup(i):
    return np.unique(owners[end[i-1] if i else 0:end[i]])
def scan(i):
    return np.flatnonzero(np.any(refs==i,axis=1))
def cost(f,i,r):
    a=[]
    for _ in range(r):
        t=perf_counter()
        v=f(i)
        a.append((perf_counter()-t)*1e6)
    return v,round(median(a),2)
for i in [1,1000,100000,500000]:
    x,a=cost(lookup,i,101)
    y,b=cost(scan,i,7)
    assert np.array_equal(x,y)
    print("item, direct dependents, median indexed us, scan us",i,len(x),a,b)
    seen={i}
    pending=[i]
    while pending:
        j=pending.pop()
        for v in owners[end[j-1]:end[j]]:
            if int(v) not in seen:
                pending.append(int(v))
                seen.add(int(v))
    print("transitive descendants",len(seen)-1)

