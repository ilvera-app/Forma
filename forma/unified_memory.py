"""Cross-task metric learning, analogy and role-independent transfer of induced terms."""
import math,itertools
from collections import Counter
import numpy as np
from . import unified_search as u,meaning as m
from .paths import key,require,sha,read,canonical
from . import concepts as c

def describe(rows):
    xs=list(zip(*(x for x,y in rows),strict=True));ys=tuple(y for x,y in rows)
    # Aggregate over roles, keeping the per-role signatures to solve the assignment later.
    role=np.array([[*m.metrics(x),*m.association(x,ys)]for x in xs],dtype="f")
    between=np.array([m.association(a,b)for i,a in enumerate(xs)for j,b in enumerate(xs)if i!=j]or [[0.]*29],dtype="f")
    shape=np.r_[len(xs),m.metrics(ys),role.mean(0),role.max(0),role.min(0),between.mean(0)].astype("f")
    return shape,role

def record(sid,rows,terms):
    if not terms:return None
    t=c.Term.read(terms[0])
    x,roles=describe(rows)
    ops=Counter(q.name for q in t.parts())
    codes=[];seen=set()
    for q in [t,*t.parts()]:
        if not q.uses or q.size<2 or not q.uses<=set(range(len(roles)))or q in seen:continue
        seen.add(q);codes.append(q.code)
    if not codes:return None
    return dict(id=sid,x=x.tolist(),roles=roles.tolist(),codes=codes,
                activity=[float(ops[k]>0)+float(k==t.name)for k in u.KERNELS])

def project(records):
    # Regularized multivariate least squares on observed operator use. No subject labels.
    x=np.array([r["x"]for r in records],dtype="d");y=np.array([r["activity"]for r in records],dtype="d")
    mu=x.mean(0);sd=np.maximum(x.std(0),.18)
    z=np.clip((x-mu)/sd,-4.,4.)
    v=np.linalg.solve(z.T@z+np.eye(z.shape[1])*64,z.T@(y-y.mean(0)))
    return {k:a.tolist()for k,a in dict(mu=mu,sd=sd,offset=y.mean(0),weights=v).items()}

class Bank:
    def __init__(self,records,projection):
        self.items=records
        self.mu,self.sd,self.offset,self.w=[np.asarray(projection[k],dtype="f")for k in ("mu","sd","offset","weights")]
        self.x=np.clip((np.array([r["x"]for r in records],dtype="f")-self.mu)/self.sd,-4.,4.)
        self.act=np.array([r["activity"]for r in records],dtype="f")
        self.decoded=[[c.Term.read(t)for t in r["codes"]]for r in records]
        self.roles=[np.array(r["roles"],dtype="f")for r in records]
    def consult(self,rows):
        x,r=describe(rows)
        z=np.clip((x-self.mu)/self.sd,-4.,4.)
        y=np.clip(z@self.w+self.offset,0.,2.)
        distance=((self.x-z)**2).mean(1)+.15*((self.act-y)**2).sum(1)
        ids=np.argsort(distance,kind="stable")[:80]
        weights=np.exp(-(distance[ids[:20]]-distance[ids[0]])*4)
        counts=weights@self.act[ids[:20]]/weights.sum()
        activity=.52*y+.48*counts
        prior={k:float(v)for k,v in zip(u.KERNELS,activity)}
        seen=set();routes=[];freq=Counter()
        for i in ids:
            old=self.roles[i]
            cost=((old[:,None,:]-r[None,:,:])**2).mean(2)
            for term in self.decoded[i]:
                uses=sorted(term.uses)
                if len(uses)>len(r):continue
                perms=itertools.permutations(range(len(r)),len(uses))
                best=min(perms,key=lambda v:sum(cost[a,b]for a,b in zip(uses,v)))
                t=term.substitute({j:c.arg(k)for j,k in zip(uses,best)})
                freq[t]+=math.exp(-float(distance[i]))
                if t not in seen and t.size>=3:
                    seen.add(t);routes.append(t)
        return (routes[:96],prior),freq
