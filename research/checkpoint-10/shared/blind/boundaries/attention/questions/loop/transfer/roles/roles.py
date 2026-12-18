from pathlib import Path
import sys
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B.parent))
from build import *
from scipy.optimize import linear_sum_assignment
import math
from bench import rows

def draws(rng,n,d):
    a=rng.integers(-48,49,size=(n,d))
    return np.where(rng.random((n,d))<.30,rng.choice([-1,0,0,1,2],(n,d)),a)
def features(x):
    # All features commute with permutations of slots.
    r=x[:,:,None];s=x[:,None,:]
    z=x/48.
    f=np.stack([z,z**2,z**3,x<0,x<=0,x==0,x==1,x==-1,x==2,x>2,x>1,
                x<=-2,x< -8,x>8,(x%2)==0,abs(x)<3,
                (r>s).mean(2),(r==s).mean(2),x==x.max(1)[:,None],
                x==x.min(1)[:,None],(r+s>0).mean(2),x==abs(x).max(1)[:,None],
                (abs(r)>abs(s)).mean(2),x==(-abs(x).max(1))[:,None]],axis=2).astype('f')
    f-=f.mean(0)
    return f
def moments(x,y):
    # y is [rules, observations].
    n,d=x.shape
    f=features(x)
    return ((2*y.astype('f')-1)@f.reshape(n,-1)/n).reshape(len(y),d,-1)
def source_bank(d,seed=822):
    r=library(d)
    x=draws(np.random.default_rng(seed+d),4096,d)
    V=table(r,x)
    return moments(x,V)
def train():
    rng=np.random.default_rng(3291)
    orig=[];noisy=[]
    for d in (3,4,5):
        clean=source_bank(d)
        rules=library(d)
        x=draws(rng,512,d)
        v=table(rules,x)
        for start in range(0,512,16):
            idx=slice(start,start+16)
            raw=moments(x[idx],v[:,idx])
            orig.append(clean.reshape(-1,clean.shape[-1]))
            noisy.append(raw.reshape(-1,raw.shape[-1]))
    a,b=np.vstack(noisy).astype(float),np.vstack(orig).astype(float)
    # Regress noise-free moments on observations. A regularized Mahalanobis
    # distance gives less weight to redundant and poorly observed directions.
    M=np.linalg.solve(a.T@a+np.eye(a.shape[1])*len(a)*.0001,a.T@b)
    noise=b-a@M
    W=np.linalg.inv(noise.T@noise/len(a)+np.eye(a.shape[1])*.0003)
    print('training slot examples',len(a),'relative fit error',np.linalg.norm(noise)/np.linalg.norm(b))
    np.savez(B/'metric.npz',M=M.astype('f'),W=W.astype('f'))
def align(S,raw,model):
    # S is [rules, old slots, features]. Extra query slots may stay unused.
    if model is not None:
        v=raw@model['M'];W=model['W']
    else:v=raw;W=np.eye(raw.shape[-1],dtype='f')
    cross=(S.reshape(-1,S.shape[2])@(W@v.T)).reshape(len(S),S.shape[1],len(v))
    cost=(v@W*v).sum(1)
    both=np.concatenate([cost-2*cross,cost+2*cross],axis=0)
    return np.stack([linear_sum_assignment(c)[1] for c in both]).reshape(2,len(S),-1)
def neighbors(p,n):
    out=[]
    for j in range(len(p)):
        for t in range(n):
            if t==p[j]:continue
            u=np.where(p==t)[0]
            if len(u) and u[0]<j:continue
            z=p.copy()
            if len(u):z[u[0]]=p[j]
            z[j]=t
            out.append(z)
    return np.asarray(out)
if __name__=='__main__':
    with threadpool_limits(limits=1):train()
