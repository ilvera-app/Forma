"""Position-only experimental policies. No target count or column information."""
import random
from collections import defaultdict

def signatures(samples):
    # Compare changing columns within rows of the same anonymous shape.
    width=len(samples[0][0])
    groups=defaultdict(list)
    for i in range(width):
        s=tuple(str(x[i]) for x,_ in samples)
        if len(set(s))>1:groups[s].append(i)
    tables=[]
    for _,rows in samples:
        block={}
        for row in rows.values():
            k=tuple(sorted(row))
            if k in block:block[k]=None
            else:block[k]=row
        tables.append(block)
    candidates=[]
    for shape in sorted(set.intersection(*(set(b) for b in tables))):
        if any(b[shape] is None for b in tables):continue
        mapping=defaultdict(list)
        for col in shape:
            s=tuple(b[shape][col] for b in tables)
            if s in groups:mapping[tuple(groups[s])].append(col)
        if mapping:candidates.append(dict(mapping))
    best=max(map(len,candidates),default=0)
    winners=[m for m in candidates if len(m)==best]
    return winners[0] if len(winners)==1 else {}

def separate(samples):
    groups=signatures(samples)
    mask=[0]*len(samples[0][0])
    for g in groups:
        if len(g)>1:
            for j in g[len(g)//2:]:mask[j]=1
    return tuple(mask) if any(mask) else None

def infer(ask,width,policy,rng=None,budget=8):
    samples=[ask((0,)*width),ask((1,)*width)]
    prior=set()
    for bit in range(budget-2):
        if policy=='passive':break
        if policy=='adaptive':
            q=separate(samples)
            if q is None or q in prior:break
        elif policy=='coding':
            if bit>=(width-1).bit_length():break
            q=tuple((j>>bit)&1 for j in range(width))
        elif policy=='random':q=tuple(rng.randrange(2) for _ in range(width))
        else:raise ValueError(policy)
        prior.add(q)
        samples.append(ask(q))
    found=signatures(samples)
    if not found or any(len(g)>1 for g in found):return {},len(samples)
    return {g[0]:sorted(cols) for g,cols in found.items()},len(samples)

def match(mapping,values,rows,decide):
    if not mapping:return []
    cols=sorted(mapping)
    if any(values[j] is None for j in cols):return []
    return decide([mapping[j] for j in cols],[values[j] for j in cols],rows)[1]
