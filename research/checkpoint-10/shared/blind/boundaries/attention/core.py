from pathlib import Path
import sys
A=Path(__file__).resolve().parent
sys.path.insert(0,str(A.parents[1]))
from collect import np,D,json,hashlib
import time,os
os.environ['OMP_NUM_THREADS']='1'
from collections import Counter

def example(a,b,threshold,extra=False):
    u=Counter(map(int,a[:32]));v=Counter(map(int,b[32:]))
    symbols=sorted(u.keys()|v.keys())
    n=np.array([u[t]+v[t] for t in symbols])
    y=np.array([u[t] for t in symbols])
    M=np.array([[(t>>(2*e))&3!=3 for e in range(8)] for t in symbols],int)
    if extra:
        M=np.bitwise_xor(M,np.roll(M,1,axis=1))
    return n,M,threshold,y

def decide(total,threshold,lo,hi):
    yes=(lo<=threshold)&(hi>=total-threshold)&(total<=2*threshold)
    no=(hi>threshold)|(total-lo>threshold)
    assert np.all(yes|no)
    return yes&no,yes

def teacher(ex):
    n,M,t,y=ex
    k=len(n);idx=np.arange(1<<k)
    bits=1<<np.arange(k)
    read=((idx[:,None]&bits)>0).astype(int)
    # Every mask describes what a teacher could certify after these exact reads.
    a=read*y;b=read*(n-y)
    total=n@M
    lo=np.maximum(a@M,total-32+(b@(1-M)))
    hi=np.minimum(total-b@M,32-(a@(1-M)))
    unknown,_=decide(total,t,lo,hi)
    score=np.where(unknown.any(1),1000,read@n)
    # Fast subset DP, minimum final price among all sufficient supersets.
    for i in range(k):
        z=score.reshape(-1,2,1<<i)
        np.minimum(z[:,0],z[:,1],out=z[:,0])
    assert score[0]<=64
    return score

def visible(n,M,t,a,b):
    # a and b contain disclosed counts only. Unread entries are both zero.
    total=n@M;u=n-a-b
    ra=32-a.sum();rb=32-b.sum()
    lo=np.maximum(a@M,total-32+b@(1-M))
    hi=np.minimum(total-b@M,32-a@(1-M))
    unknown,answer=decide(total,t,lo,hi)
    if not unknown.any():return answer,None,None
    ids=np.flatnonzero(u)
    m=M[ids][:,unknown];w=n[ids]
    left=w@m;right=w.sum()-left
    smaller=np.where(left<=right,m,1-m)
    gap=(hi-lo)[unknown]
    # how much extra evidence closes the nearest decision threshold
    minbad=np.maximum(lo,total-hi)
    maxbad=np.maximum(hi,total-lo)
    margin=(maxbad-t)[unknown]
    neg=(t-minbad)[unknown]
    width=np.minimum(w,ra)-np.maximum(0,w-rb)
    def const(x):return np.full(len(ids),x)
    hit=smaller.sum(1)
    legacy=width*(1+m.sum(1))/w
    density=smaller@(1/np.minimum(left,right))
    features=np.column_stack([w,width,w/w.sum(),m.sum(1),hit,legacy,density,
        hit/w,density/w,smaller@gap,smaller@margin,smaller@neg,
        (smaller*w[:,None]>=np.minimum(left,right)).sum(1),
        (smaller*w[:,None]>=margin).sum(1),
        (w[:,None]>=w).sum(1),const(len(ids)),const(unknown.sum()),const(t),
        const(min(ra,rb)),const(w.sum()),const(w.max()),const(gap.min()),
        const(margin.min()),const(left.sum()),const(hit.max())])
    return answer,ids,features
def outcome(ex):
    n,M,t,y=ex
    return np.maximum(y@M,(n-y)@M)<=t

def traces(ex,rng):
    n,M,t,y=ex
    score=teacher(ex);a=np.zeros_like(n);b=a.copy();mask=0
    while True:
        answer,ids,F=visible(n,M,t,a,b)
        if ids is None:
            np.testing.assert_array_equal(answer,outcome(ex))
            assert score[mask]==a.sum()+b.sum()
            break
        delta=score[mask|(1<<ids)]-score[mask]
        assert delta.min()==0
        yield F,delta
        j=rng.choice(ids if rng.random()<.30 else ids[delta==0])
        a[j]=y[j];b[j]=n[j]-y[j];mask|=1<<j
