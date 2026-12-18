"""Accelerated beam. Keep the training reference in focus_search for parity checks."""
import heapq
from functools import lru_cache
from . import apprentice as a,focus_search as s
from .paths import canonical,require

# Shared type constraints across operators; the cache contains only schema indices.
_ALLOWED=tuple(tuple(frozenset(v)for v in desc)for desc,_,_ in s.ACTIONS)
_LENGTHS=tuple(map(len,s.NAMES))
_SQUARE=s.IDS["({0} * {1})"]

@lru_cache(maxsize=256)
def compatible(types):
    slots={field:tuple(i for i,t in enumerate(types)if t<=field)
           for field in set(f for fields in _ALLOWED for f in fields)}
    return [(j,tuple(slots[f]for f in fields))for j,fields in enumerate(_ALLOWED)
            if all(slots[f]for f in fields)]

def queue(pool,first,importance,limit):
    lengths=[len(q.text)for q,_,_ in pool]
    sizes=[q.size for q,_,_ in pool]
    work=[]
    push=work.append
    for j,groups in compatible(tuple(frozenset(t)for _,__,t in pool)):
        base=-.86*float(importance[j])
        sym=s.ACTIONS[j][2]
        width=_LENGTHS[j]
        if len(groups)==1:
            for x in groups[0]:
                if x>=first and sizes[x]<=6:push((base+.8*sizes[x]+.045*(width+lengths[x]),j,(x,)))
            continue
        binary=len(groups)==2
        for x in groups[0]:
            sx=sizes[x];lx=lengths[x]+width
            for y in groups[1]:
                if x==y and j!=_SQUARE or sym and y<x:continue
                size=sx+sizes[y]
                if size>6:continue
                early=x<first and y<first
                length=lx+lengths[y]
                if binary:
                    if not early:push((base+.8*size+.045*length,j,(x,y)))
                    continue
                for z in groups[2]:
                    if z==x or z==y or early and z<first or sizes[z]+size>6:continue
                    push((base+.8*(size+sizes[z])+.045*(length+lengths[z]),j,(x,y,z)))
    if len(work)>8*limit:return heapq.nsmallest(limit,work)
    work.sort()
    return work[:limit]

def propose(rows,model,budget=420,learned=True):
    if not learned:return s.propose(rows,model,budget,False)
    rows=sorted(rows,key=canonical)
    pool=a.initial([x for x,y in rows]);goal=tuple(y for x,y in rows)
    out={};seen=set()
    used=first=0
    role,outer=s.weights(model,s.features(rows))
    mix=.34*role+.66*outer
    def admit(v):
        t,values,_=v
        if all(a.same(x,y)for x,y in zip(values,goal,strict=True)):out[t.text]=t
        fp=canonical(values)
        if fp in seen:return False
        seen.add(fp)
        return True
    for v in pool:admit(v)
    for level in range(3):
        candidates=[]
        remaining=budget-used
        limit=remaining if level!=1 else max(1,int(.72*remaining))
        for _,j,ix in queue(pool,first,mix if level else role,limit):
            item=a.Expr(s.NAMES[j],tuple(pool[k][0]for k in ix))
            used+=1
            q=a.simulate(item,ix,pool)
            if q is None or not admit(q)or level>=2:continue
            merit=a.similarity(q[1],goal)+.115*float(role[j])-.045*q[0].size
            candidates.append((-merit,q))
        if used>=budget or not candidates:break
        first=len(pool)
        candidates.sort(key=lambda t:(t[0],len(t[1][0].text),t[1][0].text))
        pool.extend(q for _,q in candidates[:6])
    require(used<=budget,"Budget exceeded")
    return sorted(out.values(),key=lambda t:(t.size,len(t.text),t.text))[:36],used
