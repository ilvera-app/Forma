from overlap import *
def bounds(n,L,H,mask):
    # extrema under integer box bounds and the equality sum(x)=32
    low=L@mask;high=H@mask
    return (np.maximum(low,32-H.sum(1)[:,None]+high),
            np.minimum(high,32-L.sum(1)[:,None]+low))
def boxes(symbols,n,groups):
    T=np.array([[int(t in s) for t in symbols] for s in groups])
    a,b=np.where(np.all(T[:,None,:]|T[None,:,:],axis=2))
    L=(1-T[b])*n
    H=T[a]*n
    keep=(L.sum(1)<=32)&(H.sum(1)>=32)
    return L[keep],H[keep]
def probe(n,L,H,truth,mask,threshold=24):
    price=reads=0
    total=n@mask
    while True:
        lo,hi=bounds(n,L,H,mask)
        # Existence of an allocation with BOTH sources below or at threshold
        ok=(np.maximum(lo,total-threshold)<=np.minimum(hi,threshold)).any(0)
        fail=((hi>threshold)|(total-lo>threshold)).any(0)
        assert np.all(ok|fail)
        actual=np.maximum(truth@mask,(n-truth)@mask)<=threshold
        assert np.all(np.where(actual,ok,fail))
        need=ok&fail
        if not need.any():return reads,price
        lo,hi=bounds(n,L,H,np.eye(len(n),dtype=int))
        width=hi.max(0)-lo.min(0)
        # Prefer uncertain cheap patterns related to many unresolved edits.
        impact=mask[:,need].sum(1)
        score=width*(1+impact)/n
        j=np.argmax(score)
        assert width[j]>0
        reads+=1;price+=n[j]
        ok=(L[:,j]<=truth[j])&(truth[j]<=H[:,j])
        L,H=L[ok],H[ok];L[:,j]=H[:,j]=truth[j]
        valid=(L.sum(1)<=32)&(H.sum(1)>=32)
        L,H=L[valid],H[valid]
        assert len(L)
def main():
    groups=list(map(set,json.loads((D/'families.json').read_text())))
    rows=np.load(D/'eval.npz')['rows']
    if "--unrestricted" in sys.argv:groups=[set(map(int,rows.flatten()))]
    for tau in [8,16,24]:
        costs=[];ambiguous=0
        for i,r in enumerate(rows):
            l=Counter(map(int,r[:32]));h=Counter(map(int,rows[i-1,32:]))
            c=l+h
            # Sorting removes insertion order, which could reveal source.
            symbols=sorted(c)
            n=np.array([c[t] for t in symbols]);truth=np.array([l[t] for t in symbols])
            L,H=boxes(symbols,n,groups)
            mask=np.array([[(t>>(2*e))&3!=3 for e in range(8)] for t in symbols],int)
            costs.append(probe(n,L,H,truth,mask,tau))
            lo,hi=bounds(n,L,H,mask);total=n@mask
            ok=(np.maximum(lo,total-tau)<=np.minimum(hi,tau)).any(0)
            fail=((hi>tau)|(total-lo>tau)).any(0)
            ambiguous+=sum(ok&fail)
        print('threshold',tau,'unresolved of 7504',ambiguous,'queries',Counter(x for x,y in costs),'total source labels read',sum(y for x,y in costs),'of',len(rows)*64)
if __name__=='__main__':main()
