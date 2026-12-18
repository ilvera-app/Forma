"""Discover a loss of information after a sequence of bijections.
A compact region is a set of channels whose observed sum determines
their joint output. Infer its grouping and coding by replay."""
import numpy as np
from .order_search import solve,subsets
from .relation_model import STATES

def projection(before,after,queries):
    # All partitions can be checked by dynamic programming over channel sets.
    n,h=after.shape
    masks=np.arange(1,1<<h)
    selected=((masks[:,None]>>np.arange(h))&1)
    left=before@selected.T
    right=after@selected.T
    valid=np.flatnonzero((left==right).all(0))
    changes=(before!=after).any(0)
    full=int(changes@(1<<np.arange(h)))
    if full==0:return queries.copy(),0.
    clues=[]
    for i in valid:
        mask=int(masks[i])
        if not (mask&full):continue
        pos=np.flatnonzero(selected[i])
        count=left[:,i]
        vals,first,inv=np.unique(count,return_index=True,return_inverse=True)
        if len(vals)<2:continue
        labels=after[:,pos]
        if not (labels[first[inv.reshape(-1)]]==labels).all():continue
        # The emissions are observed codes. Infer a missing code only when
        # all observed codes are nested, up to uncertainty about tied ranks.
        pred=np.zeros((len(queries),len(pos)))
        q=queries[:,pos].sum(1)
        for val,row in zip(vals,labels[first]):
            pred[q==val]=row
        pred[q==len(pos)]=1
        pred[q==-len(pos)]=-1
        if np.all(np.diff(labels[first],axis=0)>=0):
            for j,total in enumerate(q):
                if np.any(pred[j]) or total!=int(total):continue
                l=labels[first[vals<total][-1]]if np.any(vals<total)else -np.ones(len(pos))
                u=labels[first[vals>total][0]]if np.any(vals>total)else np.ones(len(pos))
                tied=l!=u
                if tied.any():
                    pred[j]=l
                    pred[j,tied]=(total-l[~tied].sum())/tied.sum()
        complexity=len(pos)+1+len(vals)/max(1,n)
        clues.append((mask,pos,pred,complexity))
    best=[None]
    def cover(mask,cost,indices):
        if best[0] is not None and best[0][0]<cost:return
        missing=full&~mask
        if not missing:
            if best[0] is None or cost<best[0][0]:best[0]=(cost,indices)
            return
        need=missing&-missing
        for i,(add,_,_,extra)in enumerate(clues):
            if add&need and not (add&mask):cover(mask|add,cost+extra,indices+[i])
    cover(0,0.,[])
    if best[0] is None:return None
    y=queries.astype(float).copy()
    for i in best[0][1]:
        _,pos,value,_=clues[i]
        y[:,pos]=value
    return y,best[0][0]

def induce(x,z,q):
    h=z.shape[1]
    sub=subsets(x.shape[1],h)
    matches=np.flatnonzero((x[:,sub].sum(2)==z.sum(1,keepdims=True)).all(0))
    if len(matches)!=1:return None
    cols=sub[matches[0]]
    keys=np.setdiff1d(np.arange(x.shape[1]),cols)
    a,b=x[:,cols],q[:,cols]
    c,t=x[:,keys],q[:,keys]
    found=solve(a,z,c,b,t)
    if found is not None:return found[0],1.,0.,1.
    candidates=[]
    for j in range(len(keys)):
        for sign in (-1,1):
            good=c[:,j]==sign
            if min(good.sum(),(~good).sum())<7:continue
            rem=np.arange(len(keys))!=j
            # Re-indexing changes the bounded search order but cannot introduce
            # new observations. Do not retry predictions after evaluation.
            for retry in range(3):
                rng=np.random.default_rng(433+retry)
                u,v,w=[np.arange(d)if not retry else rng.permutation(d)for d in (h,h,len(keys)-1)]
                found=solve(a[good][:,u],z[good][:,v],c[good][:,rem][:,w],np.vstack([a[~good],b])[:,u],
                    np.vstack([c[~good],t])[:,rem][:,w],limit=64)
                if found is None:continue
                latent=found[0][:,np.argsort(v)]
                history=latent[:sum(~good)]
                if np.any(history==0):continue
                pred=latent[sum(~good):].copy()
                change=t[:,j]!=sign
                compressed=projection(history,z[~good],pred[change])
                if compressed is None:continue
                pred[change]=compressed[0]
                candidates.append((compressed[1],pred,good.mean()))
                break
    if not candidates:return None
    scores=np.array([-score for score,_,_ in candidates])
    weights=np.exp(scores-scores.max())
    pred=np.average([p for _,p,_ in candidates],axis=0,weights=weights)
    return pred,0.,min(-scores)/h,max(c[2]for c in candidates)
