"""Infer ordered actions on anonymous channels. No task IDs or known transition maps."""
from functools import lru_cache
import itertools
import numpy as np
from .relation_bank import subsets

@lru_cache(None)
def tables(d):
    # Precompute the action of relabeling on a bit vector. d <= 8.
    perms=np.array(list(itertools.permutations(range(d))),np.uint8)
    bits=1<<np.arange(d)
    states=np.arange(1<<d)
    x=((states[:,None]&bits)>0).astype(np.int16)
    y=(x[:,perms]@bits.astype(np.int16)).astype(np.uint8)
    return y,x.sum(1).astype(np.uint8),x

def solve(data,z,c,qd,query,limit=72):
    """Data and end states are related by an unknown sequence of conditional bijections.
    Work backwards. The last applicable transformation must preserve pairwise
    distances when it is undone, after conditioning on the remaining inputs.
    """
    d=data.shape[1]
    trans,pop,states=tables(d)
    bits=1<<np.arange(d)
    payload=((data>0)@bits).astype(np.uint8)
    target=((z>0)@bits).astype(np.uint8)
    qt=((qd>0)@bits).astype(np.uint8)
    groups=(c>0)@(1<<np.arange(c.shape[1]))
    qg=(query>0)@(1<<np.arange(c.shape[1]))
    dist=pop[payload[:,None]^payload[None]]
    width=c.shape[1]
    equal=groups[:,None]==groups[None]
    if np.any((dist!=pop[target[:,None]^target[None]])&equal):return None
    work=[limit]
    paths=[]
    def visit(before,after,group,remaining,history):
        if work[0]<=0:return
        work[0]-=1
        left=before if before is not None else payload
        if not remaining:
            options=np.arange(trans.shape[1])
            for i,j in zip(left,after):
                options=options[trans[i,options]==j]
                if not len(options):return
            paths.append((history,options[:16]))
            return
        branches=[]
        for k in remaining:
            same=group[:,None]^group[None]
            a,b=np.where(((group[:,None]&(1<<k))>0)&(same==(1<<k)))
            if len(a)<2:continue
            for side in [0,1]:
                src,dst=(after,left)if side==0 else (left,after)
                ids=None
                for i,j in zip(a,b):
                    row=trans[src[i]]
                    delta=pop[dst[i]^dst[j]]
                    if ids is None:ids=np.flatnonzero(pop[row^src[j]]==delta)
                    else:ids=ids[pop[row[ids]^src[j]]==delta]
                    if not len(ids):break
                if len(ids):
                    branches.append((len(ids),k,side,ids))
        for count,k,side,ids in sorted(branches,key=lambda v:v[:3]):
            active=(group&(1<<k))>0
            others=tuple(i for i in remaining if i!=k)
            for op in ids[:16]:
                src=(after if side==0 else left).copy()
                src[active]=trans[src[active],op]
                visit(src if side else left,after if side else src,
                      group&~(1<<k),others,history+[(k,side,int(op))])
                if paths or work[0]<=0:return
    visit(None,target,groups,tuple(range(width)),[])
    if not paths:return None
    history,options=paths[0]
    def apply(u,g):
        t=u.copy()
        for k,side,op in history:
            if side:
                active=(g&(1<<k))>0
                t[active]=trans[t[active],op]
        out=trans[t[:,None],options]
        for k,side,op in reversed(history):
            if not side:
                active=(g&(1<<k))>0
                out[active]=np.argsort(trans[:,op])[out[active]]
        return out
    if not (apply(payload,groups)==target[:,None]).all():raise ValueError("inconsistent path")
    return (states[apply(qt,qg)].mean(1)*2-1),history,limit-work[0]

def discover(x,y,q):
    """Seek a compact transition chain. Permit a final conditional loss of information.
    In that case learn the remaining effect in the recovered coordinates.
    """
    from .relation_bank import local
    d=y.shape[1]
    signal=np.zeros((len(q),d))
    support=np.zeros(len(q))
    if d>8 or x.shape[1]<=d:return signal,support
    sub=subsets(x.shape[1],d)
    possible=np.flatnonzero((x[:,sub].sum(2)==y.sum(1,keepdims=True)).all(0))
    if len(possible)!=1:return signal,support
    cols=sub[possible[0]]
    keys=np.setdiff1d(np.arange(x.shape[1]),cols)
    a,b=x[:,cols],q[:,cols]
    c,t=x[:,keys],q[:,keys]
    found=solve(a,y,c,b,t)
    if found is not None:return found[0],np.ones(len(q))
    # If a slice is reversible, use its latent coordinates as a basis for a
    # nonlinear neighboring slice. Require highly predictable residual links.
    best=-np.inf
    for j in range(len(keys)):
        for sign in (-1,1):
            good=c[:,j]==sign
            if min(good.sum(),(~good).sum())<9:continue
            rem=np.arange(len(keys))!=j
            found=solve(a[good],y[good],c[good][:,rem],np.vstack([a[~good],b]),
                        np.vstack([c[~good],t])[:,rem],limit=44)
            if found is None:continue
            tmp=found[0]
            prev=tmp[:sum(~good)]
            proposal=tmp[sum(~good):].copy()
            if np.any(prev==0):continue
            diff=t[:,j]!=sign
            prediction,peak,lik=local(prev,y[~good],proposal)
            prediction=prediction[diff]
            quality=float(np.mean(lik))
            if quality>best:
                proposal[diff]=prediction
                signal=proposal
                support=np.where(diff,.5,.75)
                best=quality
    return signal,support
