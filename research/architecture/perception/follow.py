import observer as o
from functools import lru_cache
import statistics
order=sorted(range(1,128),key=lambda x:min(x.bit_count(),8-x.bit_count()))
@lru_cache(None)
def useful(left):
    return next(x for x in order if 0<(left&o.yes[x])<left)
def weighted(base):
    levels=[sum(1<<j for j,h in enumerate(o.H) if len(h)==i) for i in range(1,9)]
    def size(left):
        return sum((left&m).bit_count()*base**i for i,m in enumerate(levels))
    @lru_cache(None)
    def choose(left):
        n=size(left)
        return min(order,key=lambda x:abs(n-2*size(left&o.yes[x])))
    return choose
def measure(f):
    ans=[]
    for j,h in enumerate(o.H):
        if any(g.bit_count()>2 for g in h):continue
        left=o.ALL
        n=0
        while left.bit_count()>1:
            x=f(left)
            left=o.update(left,x,o.predict(h,x))
            n+=1
        assert left==1<<j
        ans.append(n)
    print(len(ans),[sum(x<=k for x in ans) for k in (8,12,16)],statistics.median(ans),max(ans))
for name,f in [('skip',useful),('split',o.split),('simple',weighted(4))]:
    print(name)
    measure(f)
# If two flips each preserve a match, their symmetric difference must too.
from itertools import combinations
def challenge(log,ask):
    seen={x:y for x,y,_ in log}
    calls=0
    for a,b in combinations([x for x in seen if seen[x]],2):
        x=a^b
        if x not in seen:
            calls+=1
            seen[x]=ask(x)
        if not seen[x]:
            return (a,b,x),calls
    return None,calls

def check(ask):
    left,log=o.infer(ask)
    witness,n=challenge(log,ask)
    return o.decode(left),witness,n
outside=[]
for a,b,c,d in combinations(range(8),4):
    for i,j,k in [(b,c,d),(c,b,d),(d,b,c)]:
        def either(x):
            return ((x>>a)^(x>>i))&1==0 or ((x>>j)^(x>>k))&1==0
        h,w,n=check(either)
        assert h and w and either(w[0]) and either(w[1]) and not either(w[2])
        outside.append(n)
print('OR false unique fits caught',len(outside),'extra calls median',statistics.median(outside),'max',max(outside))
inside=[]
for h in o.H:
    fit,w,n=check(lambda x:o.predict(h,x))
    assert w is None and (fit is None or h==fit)
    inside.append(n)
print('in-family false challenges 0 of',len(inside),'extra calls median',statistics.median(inside),'max',max(inside))
# Negative control. A higher-order exception can survive pair checks.
def triple(x):
    return x&7 != 7
fit,w,n=check(triple)
assert fit and w is None and o.predict(fit,7) and not triple(7)
print('missed triple exception at mask 7 after',n,'extra calls')
