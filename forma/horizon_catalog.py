"""A bounded procedure index. Fit ranking coefficients on a separate development catalog."""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
import time,math
from .paths import require


@dataclass
class Evidence:
    ids:np.ndarray
    x:np.ndarray
    touched:int
    clusters:int


class Catalog:
    def __init__(self,code,dense,frequency):
        from sklearn.cluster import MiniBatchKMeans
        from scipy.sparse import csr_matrix
        self.dense=dense
        self.frequency=frequency
        i,j=np.nonzero(code)
        tags=code[i,j]
        self.matrix=csr_matrix((frequency[tags]**2,(i,tags)),shape=(len(code),len(frequency)))
        self.norm=np.sqrt(np.maximum(1e-8,np.asarray(self.matrix.power(2).sum(axis=1)).ravel()))
        self.postings=self.matrix.tocsc()
        self.df=np.diff(self.postings.indptr)
        k=min(192,max(2,len(code)//48))
        fit=MiniBatchKMeans(n_clusters=k,n_init=1,max_iter=30,batch_size=1024,random_state=31297)
        assignments=fit.fit_predict(dense)
        c=fit.cluster_centers_
        self.centers=c/np.maximum(np.linalg.norm(c,axis=1,keepdims=True),1e-8)
        self.buckets=[np.flatnonzero(assignments==j) for j in range(k)]
        self.lead=code[:,:12]

    def probe(self,query,vector,clusters=0):
        tags=query[query!=0].astype(np.int32)
        weights=self.frequency[tags]**2
        qnorm=max(float(np.linalg.norm(weights)),1e-8)
        seen=[]
        for t in tags[np.argsort(self.df[tags],kind="stable")]:
            if 0<self.df[t]<=len(self.dense)*.08:
                seen.append(self.postings.indices[self.postings.indptr[t]:self.postings.indptr[t+1]])
                if len(seen)>=4:break
        if clusters or not seen:
            clusters=max(2,clusters)
            nearest=np.argsort(-(self.centers@vector),kind="stable")[:clusters]
            seen.extend(self.buckets[j]for j in nearest)
        ids=np.unique(np.concatenate(seen))
        require(len(ids)>0,"Empty index")
        z=self.dense[ids]@vector
        # Intersections for these ids only. No dense scores or scans over unseen rows.
        dot=np.zeros(len(ids),dtype=np.float32)
        common=np.zeros(len(ids),dtype=np.float32)
        lead=np.zeros(len(ids),dtype=np.float32)
        for t,w in zip(tags,weights):
            a=self.postings.indices[self.postings.indptr[t]:self.postings.indptr[t+1]]
            if not len(a):continue
            hit=a[np.minimum(np.searchsorted(a,ids),len(a)-1)]==ids
            dot[hit]+=w*w
            common[hit]+=1
            if np.any(hit):lead[hit]+=(self.lead[ids[hit]]==t).any(1)
        prior=dot/(qnorm*self.norm[ids])
        # Ties are settled by similarity and feature values before the index address.
        x=np.column_stack([prior,z,common/max(len(tags),1),np.log1p(common),lead,
                           np.log1p(self.norm[ids]),prior*z,z*z,prior*prior])
        return Evidence(ids,x,len(ids),clusters)


def features(e):
    return np.concatenate([e.x,e.x[:,:2]-e.x[:,:2].max(axis=0)],axis=1)


def fit(catalog,text,vectors,labels):
    from sklearn.linear_model import LogisticRegression
    rows=[]
    y=[]
    for i,(query,vec,target)in enumerate(zip(text,vectors,labels,strict=True)):
        e=catalog.probe(query,vec,(0,3,14)[i%3])
        x=features(e)
        # Hardest retrieved negatives and all observed positives. Never inject a missing answer.
        select=np.unique(np.concatenate([np.argsort(-x[:,j],kind="stable")[:14]for j in (0,1)]+
                          [np.flatnonzero(e.ids==target)]))
        rows.append(x[select])
        y.append(e.ids[select]==target)
    m=LogisticRegression(C=2.,max_iter=400,random_state=522).fit(np.concatenate(rows),np.concatenate(y))
    return np.r_[m.coef_[0],m.intercept_[0]]


def search(catalog,query,vector,weights):
    count=0
    visited=[]
    early=None
    for stage,depth in enumerate((0,3,14)):
        e=catalog.probe(query,vector,depth)
        score=features(e)@weights[:-1]+weights[-1]
        order=np.argsort(-score,kind="stable")
        count+=len(order)
        visited.append(e.ids)
        best=score[order[0]]
        margin=best-score[order[1]]if len(order)>1 else 0
        top=e.ids[order[:10]].tolist()
        if early is None:early=top
        if len(top)==10 and best>=.4 and margin>=1.5:break
    return dict(ranking=top,initial=early,stage=stage,unique=len(np.unique(np.concatenate(visited))),comparisons=count,
                confidence=float(best),margin=float(margin))
