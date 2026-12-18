from core import *
import itertools
from collect import random
def check():
    rng=np.random.default_rng(411)
    matches=0
    for _ in range(24):
        n=rng.multinomial(64,[.25]*4)
        M=rng.integers(2,size=(4,8))
        t=int(rng.choice([8,16,24]))
        z=np.array([(*v,32-sum(v)) for v in itertools.product(*(range(u+1) for u in n[:-1])) if 0<=32-sum(v)<=n[-1]])
        y=z[rng.integers(len(z))]
        answer=np.maximum(z@M,(n-z)@M)<=t
        prices=np.full(16,65)
        for mask in range(16):
            seen=(mask&(1<<np.arange(4)))>0
            ok=answer[np.all(z[:,seen]==y[seen],axis=1)]
            pred,ids,_=visible(n,M,t,y*seen,(n-y)*seen)
            assert (ids is None)==np.all(ok==ok[0])
            if ids is None:
                assert np.array_equal(pred,ok[0])
                prices[mask]=n[seen].sum()
            matches+=1
        exact=teacher((n,M,t,y))
        assert np.array_equal(exact,[min(prices[j] for j in range(16) if i&j==i) for i in range(16)])
    print('Independent exhaustive verification passed for',matches,'read states')
    for f in ('fresh.npy','new.npy'):
        x=np.load(A/f)
        e=[tuple(sorted((tuple(sorted(a[:32])),tuple(sorted(b[32:]))))) for a,b in zip(x[::2],x[1::2])]
        print(f,len(set(e)),'distinct pairs of source histograms')
if __name__=='__main__':check()
