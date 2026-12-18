"""Learn a context partition by compressing observations across all output channels.
The predictor receives no action IDs, time boundaries, reward labels or generator names.
"""
import numpy as np
from functools import lru_cache
from .relation_bank import subsets,normalize
from scipy.special import logsumexp

@lru_cache(None)
def projections(d,k):
    return subsets(d,k)if k else np.empty((1,0),int)

def fit(x,y,max_width=4):
    x=np.asarray(x,np.float32)
    y=np.asarray(y,np.float32)
    n,d=x.shape
    h=y.shape[1]
    bank=np.column_stack([x,np.ones(n,np.float32)])
    cross=(bank[:,:,None]*y[:,None,:]).reshape(n,-1)
    records=[]
    lookup=2.25*np.arange(n+1)
    logcosh=np.logaddexp(lookup,-lookup)
    for k in range(min(max_width,d)+1):
        ids=projections(d,k)
        code=((x[:,ids]>0)@(1<<np.arange(k))).T
        cells=1<<k
        # Marginalize identity, sign and occasional mismatch. Variables that
        # are constant inside the context receive a single shared prior.
        groups=(code[:,None,:]==np.arange(cells)[None,:,None]).reshape(-1,n).astype(np.float32)
        length=groups.sum(1)
        corr=(groups@cross).reshape(len(ids),cells,d+1,h)
        usable=np.ones((len(ids),d+1),bool)
        if k:usable[np.arange(len(ids))[:,None],ids]=False
        penalty=(-np.log(d+1-k)-np.log(2.))
        # Equal prior over two directions, a small error model and a weak
        # fair-coin component for channels with no reusable relationship.
        a=2.25*corr
        l=logcosh[abs(corr).astype(np.int32)]-logcosh[1]*length.reshape(-1,cells,1,1)+penalty
        l=np.where(usable[:,None,:,None],l,-1e10)
        peak=l.max(2)
        evidence=peak+np.log(np.exp(np.maximum(-70,l-peak[:,:,None])).sum(2))
        null=-np.log(2.)*length.reshape(-1,cells,1)
        mixed=np.logaddexp(evidence+np.log(.8),null+np.log(.2))
        strength=np.exp(np.log(.8)+evidence-mixed)
        ll=mixed.sum(1)
        group=ll.sum(1)-np.log(len(ids))-k
        count=min(len(group),16)
        keep=np.argsort(-group)[:count]
        for j in keep:
            weight=normalize(l[j],1)*np.tanh(a[j])*strength[j,:,None,:]
            records.append((float(group[j]),ids[j],weight,masked_gain(mixed[j],null[j],n,h)))
    best=sorted(records,key=lambda item:-item[0])[:16]
    return best
def masked_gain(mixed,null,n,h):
    return float((mixed-null).sum()/(n*h))

def predict(book,q):
    weights=normalize(np.array([r[0]for r in book])*.6,0)
    x=np.column_stack([q,np.ones(len(q))])
    response=[]
    for _,axes,table,_ in book:
        cell=(q[:,axes]>0)@(1<<np.arange(len(axes)))
        response.append(np.einsum("ni,nij->nj",x,table[cell]))
    estimate=np.einsum("i,ijk->jk",weights,np.asarray(response))
    return estimate,book[0][3],float(weights.max())
