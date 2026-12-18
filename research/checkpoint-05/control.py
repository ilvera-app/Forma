"""Only the coefficients are unknown. Check also a deliberately missing operation."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np
rng=np.random.default_rng(501)
train=[(x,v) for x in range(-4,5) for v in range(-4,5) if (x+v)%4]
test=[(x,v) for x in range(6,16) for v in range(-16,-6)]
def design(p):
    return np.array([[1,x,v,x*x,v*v,x*v] for x,v in p])
a,b=design(train),design(test)
assert np.linalg.matrix_rank(a)==6
coefs=rng.integers(-5,6,(6,100))
coefs[-1]=rng.choice([-3,-2,-1,1,2,3],100)
for name,y,z in [('quadratic',a@coefs,b@coefs),('missing cubic',(a[:,3]*a[:,2])[:,None],(b[:,3]*b[:,2])[:,None])]:
    for k in (5,6):
        w=np.linalg.lstsq(a[:,:k],y,rcond=None)[0]
        hit=np.abs(b[:,:k]@w-z)<1e-7
        print(name,k,'complete',hit.all(axis=0).sum(),'of',hit.shape[1],'hits',hit.sum(),'of',hit.size)
        if name=='quadratic' and k==6:assert np.array_equal(np.rint(w).astype(int),coefs)

