"""Score solutions using training analogies, actual reads and counterfactual behavior."""
import math
from collections import Counter
import numpy as np
from . import unified_search as u,concepts as c
from .reason import nearby
from .paths import canonical

def probes(rows):
    seen={canonical(x)for x,y in rows};out=[]
    for step in range(6):
        for x,y in rows:
            for j,v in enumerate(x):
                ns=nearby(v)
                if step>=len(ns):continue
                q=x[:j]+[ns[step]]+x[j+1:]
                h=canonical(q)
                if h in seen:continue
                seen.add(h);out.append((q,j,y))
    return out[:12]

def describe(rows,terms,stats,prior,freq):
    cases=probes(rows)
    n=len(terms);d=len(rows[0][0]);k=max(1,len(cases))
    ys=[y for x,y in rows]
    targets={u.atom(y)for y in ys}
    types={type(y)for y in ys}
    effects=[[u.eval_term(t,x)for x,j,y in cases]for t in terms]
    signatures=[[u.atom(v)for v in col]for col in effects]
    buckets=[Counter(v)for v in zip(*signatures)]
    equal=Counter(map(tuple,signatures))
    frames=[]
    for idx,t in enumerate(terms):
        col=effects[idx];sig=signatures[idx]
        agreement=[b[v]/n for b,v in zip(buckets,sig)]
        changes=Counter(j for v,(x,j,y)in zip(col,cases)if v is not None and not c.same(y,v))
        support=[freq[q]for q in t.parts()if q.uses]
        counts=Counter(q.name for q in t.parts())
        weights=[prior.get(q.name,0.)for q in t.parts()if q.args]
        f=[math.log1p(n),d,len(targets),idx,idx/n,idx==0,idx in stats["reused"],t.size,t.depth,len(t.uses),
           len(t.uses)/d,len(t.uses)==d,counts["literal"],counts["input"],len(counts),
           max(counts.values()),t.size/terms[0].size,prior.get(t.name,0.),max(weights,default=0),
           sum(weights)/max(1,len(weights)),freq[t],max(support,default=0),sum(support),
           len(changes)/d,sum(changes.values())/k,len(changes)==len(t.uses),
           equal[tuple(sig)]/n,sum(agreement)/k,min(agreement,default=0),max(agreement,default=0),
           sum(v is None for v in col)/k,sum(type(v)in types for v in col)/k,
           len(set(sig))/k,sum(v in targets for v in sig)/k,math.log1p(stats["matches"]),
           math.log1p(stats["effects"]),math.log1p(stats["partial"]),math.log1p(stats["guards"])]
        f.extend(int(type(ys[0])is a)for a in (bool,int,float,str,list))
        f.extend(counts[op]for op in u.KERNELS)
        f.extend(int(t.name==op)for op in u.KERNELS)
        frames.append(f)
    x=np.asarray(frames,dtype="f")
    return np.column_stack((x,x[:,:38]-x[:,:38].mean(0)))
