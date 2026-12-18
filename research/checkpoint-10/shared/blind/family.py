"""Learn groups of patterns from development. Encode a point in one count simplex."""
from collect import *
from math import comb
from collections import Counter
import bisect

def rank(items):
    return sum(comb(a,i+1) for i,a in enumerate(items))
def unrank(v,k,n):
    assert 0<=v<comb(n,k)
    out=[]
    while k:
        lo=k-1; hi=n
        while hi>lo+1:
            mid=(lo+hi)//2
            if comb(mid,k)<=v:lo=mid
            else:hi=mid
        out.append(lo);v-=comb(lo,k);n=lo;k-=1
    assert v==0
    return out[::-1]

def dividers(counts):
    return [int(x)+i for i,x in enumerate(np.cumsum(counts[:-1]))]
def split(v,k,n):
    bars=[-1]+unrank(v,k-1,n+k-1)+[n+k-1]
    return [b-a-1 for a,b in zip(bars,bars[1:])]

class Families:
    def __init__(self,groups):
        self.groups=groups
        self.starts=[0]
        for s in groups:self.starts.append(self.starts[-1]+comb(63+len(s),len(s)-1))
    def encode(self,c):
        for i,s in enumerate(self.groups):
            if c.keys()<=set(s):
                return self.starts[i]+rank(dividers([c[t] for t in s]))
    def decode(self,v):
        i=bisect.bisect_right(self.starts,v)-1
        s=self.groups[i]
        return {t:a for t,a in zip(s,split(v-self.starts[i],len(s),64)) if a}
class Generic:
    # Enumerate sparse histograms first, encoding the support then its positive counts.
    def __init__(self,alphabet):
        self.A=alphabet;self.starts=[0]
        for k in range(1,len(self.A)+1):
            self.starts.append(self.starts[-1]+comb(len(self.A),k)*comb(63,k-1))
    def encode(self,c):
        if not c.keys()<=set(self.A):return
        s=sorted(c);k=len(s)
        return self.starts[k-1]+rank([self.A.index(t) for t in s])*comb(63,k-1)+rank(dividers([c[t]-1 for t in s]))
    def decode(self,v):
        k=bisect.bisect_right(self.starts,v)
        ix,r=divmod(v-self.starts[k-1],comb(63,k-1))
        return {self.A[i]:a+1 for i,a in zip(unrank(ix,k,len(self.A)),split(r,k,64-k))}
def fit(rows):
    sets=set(frozenset(map(int,r)) for r in rows)
    maximal=sorted(sorted(s) for s in sets if not any(s<t for t in sets))
    return Families(maximal),Generic(sorted(set().union(*sets)))
def check(codec,rows,b):
    fails=[];unknown=0
    for i,r in enumerate(rows):
        c=Counter(map(int,r));v=codec.encode(c)
        if v is None or v>=2**(8*b)-1:
            unknown+=int(v is None);fails.append(i);v=2**(8*b)-1
        blob=int(v).to_bytes(b,'little')
        val=int.from_bytes(blob,'little')
        if val!=2**(8*b)-1:assert codec.decode(val)==dict(c)
    return len(fails),unknown,fails[:2]
if __name__=='__main__':
    rows=np.load(D/'dev.npz')['rows']
    f,g=fit(rows)
    print('families',len(f.groups),'sizes',list(map(len,f.groups)),'alphabet',len(g.A),'bits',*[x.starts[-1].bit_length() for x in (f,g)])
    (D/'families.json').write_text(json.dumps(f.groups))
    for fn in ('family.py','families.json'):print(fn,hashlib.sha256((D/fn).read_bytes()).hexdigest())
