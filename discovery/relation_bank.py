"""Generic relational features from x, observed effects and unlabeled queries.
No benchmark, task identity, control locations or output labels at test time.
"""
import numpy as np
from functools import lru_cache
import itertools

@lru_cache(None)
def subsets(d,k):
    return np.array(list(itertools.combinations(range(d),k)))
def normalize(l,axis):
    a=np.exp(l-l.max(axis=axis,keepdims=True))
    return a/a.sum(axis=axis,keepdims=True)

def local(x,y,q):
    # Bayesian model average over low-arity projections. Integrate unknown
    # table cells under an independent symmetric Beta prior.
    n,d=x.shape
    out=[]
    for k in range(1,min(4,d)+1):
        ids=subsets(d,k)
        c=((np.vstack([x,q])[:,ids]>0)@(1<<np.arange(k))).T
        h=2**k
        offset=np.arange(len(ids))[:,None]*h
        cells=(c[:,:n]+offset).ravel()
        total=np.bincount(cells,minlength=len(ids)*h).reshape(-1,h)
        lookup=(c[:,n:]+offset).ravel()
        pos=np.stack([np.bincount(cells,weights=np.tile(a>0,len(ids)),minlength=len(ids)*h) for a in y.T],1)
        pos=pos.astype(int).reshape(len(ids),h,-1)
        neg=total[:,:,None]-pos
        prior=.045
        la=np.r_[0,np.log(np.arange(n)+prior).cumsum()]
        lb=np.r_[0,np.log(np.arange(n)+2*prior).cumsum()]
        loglik=(la[pos]+la[neg]-lb[total][:,:,None]).sum(1)-np.log(len(ids))
        mean=(pos-neg)/(total[:,:,None]+2*prior)
        pred=mean.reshape(-1,y.shape[1])[lookup].reshape(len(ids),len(q),-1)
        out.append((loglik,pred))
    score=np.vstack([s for s,_ in out])
    v=np.concatenate([v for _,v in out])
    w=normalize(score,0)
    return (v*w[:,None,:]).sum(0),w.max(0),score.max(0)/len(x)

def conserved(x,z,q):
    """Infer a latent conservation law and a partition from evidence.
    If no exact invariant exists return no opinion."""
    n,d=x.shape
    h=z.shape[1]
    if h>=d or d-h>7:return np.zeros((len(q),h)),False
    sub=subsets(d,h)
    valid=np.flatnonzero((x[:,sub].sum(2)==z.sum(1,keepdims=True)).all(0))
    if len(valid)!=1:return np.zeros((len(q),h)),False
    base=sub[valid[0]]
    keys=np.setdiff1d(np.arange(d),base)
    # Estimate conditional transport of mass from input to output. A sparse
    # match should conserve sums for each action without knowing any geometry.
    x0=x[:,base]
    u=q[:,base]
    dist=(x[:,keys][None]!=q[:,None,keys]).sum(-1)
    w=.12**dist
    cost=np.einsum("bn,ni,nj->bij",w,x0,z)
    a=np.exp((cost-cost.max((1,2),keepdims=True))*1.65)
    for _ in range(10):
        a/=a.sum(1,keepdims=True)
        a/=a.sum(2,keepdims=True)
    return np.einsum("bi,bij->bj",u,a),True

def context(x,z,q):
    """Find gates under which observations follow a simpler relation.
    Weight competing gates by evidence across all response columns."""
    d=x.shape[1]
    candidates=[]
    # Enumerate arbitrary one- and two-axis contexts, including their conjunctions.
    for k in (1,2):
        ids=subsets(d,k)
        c=((np.vstack([x,q])[:,ids]>0)@(1<<np.arange(k))).T
        m=(c[:,:len(x),None]==np.arange(2**k)).transpose(0,2,1).astype(float)
        # Shared partition, arbitrary signed links and constant channels
        b=np.c_[x,np.ones(len(x))]
        test=np.c_[q,np.ones(len(q))]
        a=np.einsum("gkn,nd,nh->gkdh",m,b,z,optimize=True)
        error=(m.sum(-1)[:,:,None,None]-abs(a))/2
        l=-2.3*error
        mass=np.exp(l)
        ev=np.log(mass.mean(2)+1e-30).sum(1)
        idx=c[:,len(x):]
        maps=(normalize(l,2)*np.tanh(a*1.15))[np.arange(len(ids))[:,None],idx]
        pred=np.einsum("gqdh,qd->gqh",maps,test)
        candidates.append((ev,pred))
    ll=np.vstack([e for e,_ in candidates])
    preds=np.concatenate([p for _,p in candidates])
    local_w=normalize(ll,0)
    global_w=normalize(ll.mean(1)*2,0)
    return (preds*local_w[:,None]).sum(0),(preds*global_w[:,None,None]).sum(0)

def features(x,z,q,neural):
    x,z,q=[a.astype(float)for a in (x,z,q)]
    sparse,peak,lik=local(x,z,q)
    a,b=context(x,z,q)
    transport,present=conserved(x,z,q)
    same=lambda v:np.broadcast_to(v,neural.shape)
    fields=[neural,sparse,a,b,transport]
    return np.stack(fields+[abs(v)for v in fields]+[same(peak),same(lik),same(float(present)),
        same(z.mean(0)),same(abs(x.T@z/len(x)).max(0))],-1)
