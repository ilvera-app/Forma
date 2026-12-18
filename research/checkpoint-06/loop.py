"""Shared learner. Proposal never reads validation tasks. Judge never reads test labels."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np
from collections import defaultdict
from dataclasses import dataclass

def products(x):
    i,j=np.triu_indices(x.shape[1])
    return x[:,i]*x[:,j]
@dataclass
class Task:
    group:str
    x:np.ndarray
    y:np.ndarray
    test:np.ndarray
    truth:np.ndarray
    binary:bool=False
    def __post_init__(self):
        self.z=products(self.x);self.q=products(self.test)
        self.a=np.c_[np.ones(len(self.x)),self.x]
        self.b=np.c_[np.ones(len(self.test)),self.test]
def solve(a,y,binary):
    if not binary:return np.linalg.lstsq(a,y,rcond=1e-10)[0]
    penalty=np.eye(a.shape[1]);penalty[0,0]=0
    return np.linalg.solve(a.T@a+penalty,a.T@y)
def predict(t,w):
    a=np.c_[t.a,t.z@w];b=np.c_[t.b,t.q@w]
    p=b@solve(a,t.y,t.binary)
    return p.clip(0,1) if t.binary else p
def losses(tasks,w):
    errors=defaultdict(list)
    for t in tasks:errors[t.group].append(np.mean((predict(t,w)-t.truth)**2))
    return {g:np.mean(v) for g,v in errors.items()}
def mean(scores):return float(np.mean(list(scores.values())))
def learn(tasks,judge):
    d=tasks[0].z.shape[1];retained=np.empty((d,0));tried=retained.copy()
    counts=defaultdict(int)
    for t in tasks:counts[t.group]+=1
    score=mean(losses(judge,retained));history=[]
    for step in range(6):
        candidates=[]
        for t in tasks:
            a=np.c_[t.a,t.z@retained]
            err=t.y-a@solve(a,t.y,t.binary)
            # Fit intercept and linear nuisance terms jointly with the correction.
            h=solve(np.c_[t.a,t.z],err,t.binary)[-d:]
            candidates.append(h/np.sqrt(counts[t.group]))
        H=np.array(candidates)
        H-=H@tried@tried.T
        _,s,V=np.linalg.svd(H,full_matrices=False)
        if s[0]<1e-9:break
        v=V[0]-tried@(tried.T@V[0]);v/=np.linalg.norm(v)
        tried=np.c_[tried,v]
        proposal=np.c_[retained,v]
        after=mean(losses(judge,proposal))
        keep=after<.99*score and score>1e-12
        history.append([score,after,keep])
        if keep:retained=proposal;score=after
    return retained,tried,history
def variants(tasks,judge,seed):
    w,tried,history=learn(tasks,judge)
    d,k=w.shape
    rng=np.random.default_rng(seed)
    rand=np.linalg.qr(rng.normal(size=(d,k)))[0]
    z=np.vstack([t.z for t in tasks]);z-=z.mean(axis=0)
    pca=np.linalg.svd(z,full_matrices=False)[2][:k].T
    return dict(linear=w[:,:0],learned=w,random=rand,pca=pca,full=np.eye(d),ungated=tried),history

