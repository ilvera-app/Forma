from train import *
from collections import Counter
import json,itertools
# Feasible unordered splits into two groups of 32. For each family pair,
# assign unique patterns, then distribute shared counts subject to the total.
def options(c,groups):
    seen=set()
    for a,b in itertools.combinations_with_replacement(groups,2):
        if not c.keys()<=a|b:continue
        lo=[0 if s in b else n for s,n in c.items()]
        hi=[n if s in a else 0 for s,n in c.items()]
        if sum(lo)>32 or sum(hi)<32:continue
        # First and last feasible points in each coordinate order. If three or
        # more allocations exist, an adjacent unit transfer gives an interior
        # alternative even when endpoints differ only by a source permutation.
        def add(x):
            y=tuple(n-v for n,v in zip(c.values(),x))
            seen.add(tuple(sorted((tuple(x),y))))
        x=lo.copy();r=32-sum(lo)
        for i in range(len(x)):
            q=min(r,hi[i]-x[i]);x[i]+=q;r-=q
        assert r==0
        add(x)
        if len(seen)>1:return sorted(seen)
        for i in range(len(x)):
            if x[i]<=lo[i]:continue
            for j in range(len(x)):
                if i==j or x[j]>=hi[j]:continue
                y=x.copy();y[i]-=1;y[j]+=1;add(y)
                if len(seen)>1:return sorted(seen)
    return sorted(seen)
def main():
    groups=list(map(set,json.loads((D/'families.json').read_text())))
    rows=np.load(D/'eval.npz')['rows']
    counts=Counter();examples=[]
    for i,r in enumerate(rows):
        l=Counter(map(int,r[:32]));h=Counter(map(int,rows[i-1,32:]))
        c=l+h
        truth=tuple(sorted(tuple(x[k] for k in c) for x in (l,h)))
        result=options(c,groups)
        assert all(any(a.keys()<=g for g in groups) for a in (l,h))
        assert result
        if len(result)==1:assert result[0]==truth
        counts[('fits_one' if any(c.keys()<=g for g in groups) else 'fails_one',len(result))]+=1
        if len(result)==2:
            other=next(a for a in result if a!=truth)
            for e in range(8):
                def loss(pair):
                    return max(sum(v for v,k in zip(t,c) if (k>>(2*e))&3!=3) for t in pair)
                if abs(loss(truth)-loss(other))>=8:
                    examples.append((i,e,list(c),truth,other,loss(truth),loss(other)))
                    break
    print(counts,'witnesses with >=8/32 change',len(examples))
    print('case, edit, symbols, truth, other, worst counts',examples[:1])
if __name__=='__main__':main()
