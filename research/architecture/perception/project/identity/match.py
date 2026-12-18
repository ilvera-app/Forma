"""Only two ordered lists of visible field tuples enter the identity search."""
from functools import lru_cache

def local(a,b):
    return [{j for j,y in enumerate(b) if any(u==v for u,v in zip(x,y,strict=True))} for x in a]

def reduce_links(g):
    g=[s.copy() for s in g]
    while True:
        old=[s.copy() for s in g]
        for _ in range(2):
            singles=[next(iter(s)) for s in g if len(s)==1]
            if len(set(singles))!=len(singles) or not all(g):return None
            g=[s.difference(singles) if len(s)>1 else s for s in g]
            g=[{i for i,s in enumerate(g) if j in s} for j in range(len(g))]
        if g==old:return g

def feasible(g):
    # Find one perfect matching. Every other matching differs by alternating cycles.
    owner={}
    def add(i,seen):
        for j in g[i]:
            if j in seen:continue
            seen.add(j)
            if j not in owner or add(owner[j],seen):
                owner[j]=i
                return True
        return False
    if not all(add(i,set()) for i in range(len(g))):return None
    reach=[{owner[j] for j in s} for s in g]
    for k in range(len(g)):
        for targets in reach:
            if k in targets:targets.update(reach[k])
    return [{j for j in s if i in reach[owner[j]]} for i,s in enumerate(g)]

def guess(a,b):
    @lru_cache(None)
    def best(i,free):
        if i==len(a):return 0,()
        def option(j):
            score,path=best(i+1,free-{j})
            return score+sum(u==v for u,v in zip(a[i],b[j])),(j,)+path
        return max(map(option,free))
    return [{j} for j in best(0,frozenset(range(len(b))))[1]]

def compose(history):
    out=[{i} for i in range(len(history[0]))]
    for g in history:
        out=[set().union(*(g[j] for j in s)) for s in out]
    return out
