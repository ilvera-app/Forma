"""Numerical concept search. Only receives observed arrays. No dataset imports."""
from functools import lru_cache
import numpy as np

def value(op,a,b=None):
    if op=="*":return a*b
    if op=="+":return a+b
    if op=="-":return a-b
    if op=="/":return np.divide(a,b,out=np.zeros_like(a),where=b!=0)
    if op=="ln":return np.log(np.maximum(1e-100,abs(a)))
    if op=="exp":return np.exp(np.clip(a,-60,60))
    if op=="sq":return a*a
    if op=="inv":return value("/",np.ones_like(a),a)
    if op=="root":return np.sqrt(abs(a))
    if op=="sin":return np.sin(a)
    if op=="cos":return np.cos(a)
    raise ValueError(op)

def run(tree,x,cache=None):
    """Compile the selected expression only. Each repeated node is evaluated once."""
    if cache is None:cache={}
    if tree in cache:return cache[tree]
    op,*args=tree
    if op=="x":out=x[:,args[0]]
    elif op=="lin":
        out=np.full(len(x),args[0],float)
        for w,t in args[1:]:out+=w*run(t,x,cache)
    else:out=value(op,*[run(t,x,cache)for t in args])
    cache[tree]=out
    return out

@lru_cache(maxsize=20000)
def size(t):
    if t[0]=="x":return 1
    if t[0]=="lin":return 1+sum(1+size(a)for w,a in t[2:])
    return 1+sum(size(a)for a in t[1:])

def signature(v):
    u=v-v.mean(1,keepdims=True)
    return u/np.maximum(np.linalg.norm(u,axis=1,keepdims=True),1e-100)

def targets(y):
    yield y,"plain"
    if np.min(y)>0 or np.max(y)<0:
        yield value("ln",y),"pos" if y[0]>0 else "neg"
    if np.min(y)>=0:yield y*y,"sqrt"
    if np.min(y)*np.max(y)>0:yield value("inv",y),"inverse"

def invert(tree,kind):
    if kind=="plain":return tree
    if kind=="pos":return ("exp",tree)
    if kind=="neg":return ("lin",0.,(-1.,("exp",tree)))
    return ("root" if kind=="sqrt" else "inv",tree)

def linear_fit(a,y,trees):
    center=a.mean(1)
    scale=np.maximum(a.std(1),1e-60)
    b=np.linalg.lstsq(((a.T-center)/scale),y-y.mean(),rcond=1e-10)[0]/scale
    return ("lin",float(y.mean()-center@b),*((float(w),t)for w,t in zip(b,trees)if abs(w)>1e-50))

def fit(x,y,depth=3):
    """Grow coordinates from compressed residuals and compose their parents."""
    base=[("x",i)for i in range(x.shape[1])]
    vals={t:a for t,a in zip(base,x.T)}
    offered={}
    def add(t,k):
        if t not in offered:offered[t]=k
    transforms=list(targets(y))
    for target,kind in transforms:
        for mode,mat in [("raw",base),("log",[("ln",t)for t in base])]:
            expr=linear_fit(np.array([run(t,x)for t in mat]),target,mat)
            add(invert(expr,kind),0)
    prior=list(base)
    atoms=list(base)
    seen=set()
    for level in range(1,depth+1):
        fresh={}
        for t in prior:
            a=vals[t]
            for op in ("sq","inv","ln","root","cos","sin","exp"):
                fresh[(op,t)]=value(op,a)
            for s in atoms:
                b=vals[s]
                for op in ("*","+","-","/"):
                    if op in ("*","+")and repr(t)>repr(s)and s in prior:continue
                    fresh[(op,t,s)]=value(op,a,b)
                fresh[("/",s,t)]=value("/",b,a)
        pool={**vals,**fresh}
        pairs=[(t,v)for t,v in pool.items()if size(t)<=22]
        a=np.array([v for t,v in pairs])
        keep=np.isfinite(a).all(1)&(np.max(abs(a),axis=1)<1e45)&(np.ptp(a,axis=1)>1e-35)
        idx=np.flatnonzero(keep)
        if not len(idx):break
        profiles=signature(a[idx])
        # Drop observed affine duplicates. Simpler expressions win ties.
        keys=np.rint(profiles[:,:12]*np.sign(profiles[:,:1])*1e8).astype(np.int64)
        _,ix=np.unique(keys,axis=0,return_index=True)
        a=a[idx[ix]]
        z=profiles[ix]
        ts=[pairs[i][0]for i in idx[ix]]
        cost=np.array([size(t)for t in ts])
        votes=np.zeros(len(ts))
        for target,kind in transforms:
            residual=target-target.mean()
            chosen=[]
            for j in range(min(7,len(x)//6,len(ts))):
                score=abs(z@residual)/max(np.linalg.norm(residual),1e-70)
                score/=1+.001*cost
                score[chosen]=-1
                best=int(score.argmax())
                if score[best]<1e-7:break
                if j==0:
                    order=np.argsort(-score)[:8]
                    votes[order]+=1/np.arange(1,len(order)+1)
                    for i in order[:2]:
                        add(invert(linear_fit(a[[i]],target,[ts[i]]),kind),level)
                votes[best]+=1/(1+j)
                chosen.append(best)
                t=linear_fit(a[chosen],target,[ts[i]for i in chosen])
                add(invert(t,kind),level)
                residual=target-run(t,x)
                if np.linalg.norm(residual)<1e-10*max(1e-50,np.linalg.norm(target-target.mean())):break
        order=np.argsort(-votes)
        prior=[ts[i]for i in order if votes[i]>0 and ts[i]not in seen][:12]
        if not prior:break
        seen.update(prior)
        atoms=list(dict.fromkeys(base+[ts[i]for i in order[:12]]))
        vals={t:pool[t]for t in atoms+prior}
    return offered

def predict(t,x,center,scale):
    with np.errstate(all="ignore"):
        raw=run(t,x)
        return center+scale*np.clip(np.nan_to_num((raw-center)/scale,nan=0.),-100,100)

def loss(p,y,sc):
    return float(np.sqrt(np.mean(((p-y)/sc)**2)))

def logerr(err):
    return np.log10(np.clip(err,1e-10,1e3))

def candidates(x,y):
    # Last quarter remains invisible to search. Each expression is checked there.
    n=len(x)*3//4
    m=y[:n].mean()
    s=max(1e-20,y[:n].std())
    with np.errstate(all="ignore"):
        programs=fit(x[:n],y[:n])
    records=[]
    for t,level in programs.items():
        p=predict(t,x,m,s)
        a,b=loss(p[:n],y[:n],s),loss(p[n:],y[n:],s)
        score=logerr(b)+.003*size(t)
        err=np.abs((p[n:]-y[n:])/s)
        features=[logerr(a),logerr(b),logerr(np.median(err)),logerr(err.max()),
            np.log1p(size(t)),level,x.shape[1],int(t[0]=="exp"),float(p.std()/s),
            float(np.max(abs(p-m))/s),float(np.std(err)),float(np.mean((p-m)>0))]
        records.append((float(score),features,t))
    return sorted(records,key=lambda item:item[0]),m,s
