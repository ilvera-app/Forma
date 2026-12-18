"""Independent challenge for a conditional latent transition.
Look for subsets whose sums are preserved, then test whether the
remaining mapping is a function of that conserved summary."""
from .order_search import solve,subsets
from .relation_model import STATES
import numpy as np

def reduce_rule(x,y,q):
    # No assumed group membership, ordering, polarity or thresholds.
    h=x.shape[1]
    states=STATES[:,:h] if h==8 else None
    if states is None:return None
    mask=(states>0).astype(int).T
    source=x@mask
    dest=y@mask
    # Compare observed trajectories with a sketch and then check every claimed match.
    weights=np.random.default_rng(763).normal(size=len(x))
    lhs=weights@source
    rhs=weights@dest
    a,b=np.where((abs(lhs[:,None]-rhs[None,:])<1e-8)&(mask.sum(0)[:,None]==mask.sum(0)))
    rules=[]
    covered=set()
    out=np.zeros_like(q,dtype=float)
    for i,j in sorted(zip(a,b),key=lambda p:int(mask[:,p[0]].sum())):
        targets=np.flatnonzero(mask[:,j])
        if not len(targets)or any(k in covered for k in targets):continue
        if not np.array_equal(source[:,i],dest[:,j]):continue
        vals,first,counts=np.unique(source[:,i],return_index=True,return_counts=True)
        if len(vals)<2:continue
        # A proposed latent coordinate must reproduce every observed response.
        labels=y[:,targets]
        if not np.array_equal(labels,labels[first[np.searchsorted(vals,source[:,i])]]):continue
        matched=q@mask[:,i]
        pred=np.zeros((len(q),len(targets)))
        for v,index in zip(vals,first):
            pred[matched==v]=labels[index]
        width=len(targets)
        pred[matched==width]=1
        pred[matched==-width]=-1
        out[:,targets]=pred
        covered.update(targets)
        rules.append((i,j))
    if len(covered)<h:return None
    return out,rules

def challenge(x,y,q):
    h=y.shape[1]
    cols=subsets(x.shape[1],h)
    possible=np.flatnonzero((x[:,cols].sum(2)==y.sum(1,keepdims=True)).all(0))
    if len(possible)!=1:return None
    base=cols[possible[0]]
    keys=np.setdiff1d(np.arange(x.shape[1]),base)
    a,b=x[:,base],q[:,base]
    c,t=x[:,keys],q[:,keys]
    found=solve(a,y,c,b,t)
    if found is not None:return found[0]
    options=[]
    for j in range(len(keys)):
        for sign in (-1,1):
            good=c[:,j]==sign
            if min(good.sum(),(~good).sum())<9:continue
            rem=np.arange(len(keys))!=j
            found=solve(a[good],y[good],c[good][:,rem],np.vstack([a[~good],b]),
                    np.vstack([c[~good],t])[:,rem],limit=44)
            if found is None:continue
            out=found[0]
            prev=out[:sum(~good)]
            pred=out[sum(~good):].copy()
            if np.any(prev==0):continue
            change=t[:,j]!=sign
            rule=reduce_rule(prev,y[~good],pred[change])
            if rule is not None:
                pred[change]=rule[0]
                options.append(pred)
    if not options:return None
    return np.mean(options,axis=0)
