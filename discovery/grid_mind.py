"""Frozen non-language world model on visible grid examples. No file or label access."""
from .grid_views import *
from .concept_joint import load_joint
from .concept_policy import p
from sklearn.ensemble import ExtraTreesClassifier
import torch

def features(a):
    h,w=a.shape
    i,j=np.indices((h,w))
    bg=mode(a)
    lab=labels(a,bg,False,True)
    sizes=np.bincount(lab.ravel())[lab]
    counts=np.bincount(a.ravel(),minlength=10)
    around=ndimage.convolve((a!=bg).astype(int),np.ones((3,3),int),mode="constant")
    rows=(a!=bg).sum(1)[:,None]+0*j
    cols=(a!=bg).sum(0)[None]+0*i
    border=np.minimum(np.minimum(i,h-i-1),np.minimum(j,w-j-1))
    num=[i,j,h-1-i,w-1-j,2*i/max(1,h-1),2*j/max(1,w-1),around,rows,cols,
         sizes,counts[a],h+0*i,w+0*i,border]
    bits=[i==0,j==0,i==h-1,j==w-1,i==h//2,j==w//2,i%2==0,j%2==0,
          border==0,around>0,around>=3,around>=5,rows==0,cols==0,a==bg,
          lab==0,sizes==1,counts[a]==1,a==np.flip(a,0),a==np.flip(a,1)]
    ext=np.pad(a,1,constant_values=10)
    colors=[a,np.flip(a,1),np.flip(a,0),np.flip(a,(0,1)),a.T if h==w else a]
    colors.extend(ext[x:x+h,y:y+w]for x in range(3)for y in range(3)if (x,y)!=(1,1))
    for axis in (0,1):
        for rev in (0,1):
            v=np.flip(a,axis)if rev else a
            b=np.full_like(v,bg)
            if axis:v=v.T;b=b.T
            last=np.full(v.shape[1],bg)
            for k,row in enumerate(v):
                b[k]=last
                last=np.where(row==bg,last,row)
            if axis:b=b.T
            colors.append(np.flip(b,axis)if rev else b)
    by_color=[]
    for c in range(10):
        if not counts[c]:
            by_color.extend([np.zeros_like(i)]*4)
            continue
        x,y=np.where(a==c)
        by_color.extend([a==c,np.isin(i,x),np.isin(j,y),(i>=x.min())&(i<=x.max())&(j>=y.min())&(j<=y.max())])
    numeric=np.stack(num+colors+bits+by_color,-1).reshape(a.size,-1)
    binary=np.stack(bits+[(v==a)for v in colors[1:]],-1).reshape(a.size,-1)
    return np.hstack([numeric,binary])

def basis(xs,ys,qs):
    if all(x.shape==y.shape for x,y in zip(xs,ys)):return xs+qs,"same"
    vv=[dict(views(x))for x in xs+qs]
    for name in vv[0]:
        if all(name in r for r in vv)and all(r[name].shape==y.shape for r,y in zip(vv,ys)):
            return [r[name]for r in vv],name
    return None,"unavailable"

@torch.inference_mode()
def neural(model,x,y,q):
    # The neural learner sees only signed observations. It predicts one class
    # per channel, including a distinct preserve-input response.
    if len(np.unique(y))==1:return np.eye(11)[np.full(len(q),y[0])]
    med=(x.min(0)+x.max(0))/2
    varies=(x.max(0)!=x.min(0))
    train=(x[:,varies]>med[varies]).astype(np.float32)*2-1
    test=(q[:,varies]>med[varies]).astype(np.float32)*2-1
    if train.shape[1]==0:return np.tile(np.bincount(y,minlength=11)/len(y),(len(q),1))
    classes=np.unique(y)
    ys=(y[:,None]==classes[None]).astype(np.float32)*2-1
    # Pick measurements by observable correlation only, up to 24.
    tx=train-train.mean(0)
    corr=np.abs(tx.T@ys)/np.sqrt((tx**2).sum(0)[:,None]+.01)
    use=np.argsort(-corr.max(1))[:24]
    unique,ids=np.unique(test[:,use],axis=0,return_inverse=True)
    rng=np.random.default_rng(43333)
    out=np.zeros((len(q),11))
    for _ in range(2):
        take=rng.choice(len(y),size=min(48,len(y)),replace=False)
        z=p(model,train[take][:,use][None],ys[take][None],unique[None])[0]
        out[:,classes]+=z[ids.flatten()]/2
    return out/np.maximum(.00001,out.sum(1,keepdims=True))

def solve(task,model):
    xs=[np.array(e["input"],dtype=int)for e in task["train"]]
    ys=[np.array(e["output"],dtype=int)for e in task["train"]]
    qs=[np.array(x,dtype=int)for x in task["queries"]]
    symbolic,prog=exact(xs,ys,qs)
    data,shape=basis(xs,ys,qs)
    def plain(grids):return [a.tolist()for a in grids]
    if data is None:
        return dict(copy=plain(qs),tree=plain(qs),neural=plain(qs),symbolic=plain(symbolic or qs),hybrid=plain(symbolic or qs),shape=shape,program=bool(prog))
    obs=[features(x)for x in data]
    x=np.vstack([q for q in obs[:len(xs)]])
    q=np.vstack([q for q in obs[len(xs):]])
    y=np.concatenate([np.where(a==b,10,b).ravel()for a,b in zip(data,ys)])
    probs=np.zeros((len(q),11))
    est=ExtraTreesClassifier(n_estimators=36,max_features=.4,random_state=731,n_jobs=1).fit(x,y)
    probs[:,est.classes_]=est.predict_proba(q)
    other=neural(model,x,y,q)
    def export(z):
        pos=0
        guessed=[]
        for a in data[len(xs):]:
            v=z[pos:pos+a.size].argmax(1).reshape(a.shape)
            guessed.append(np.where(v==10,a,v))
            pos+=a.size
        return plain(guessed)
    pure=export(probs)
    hybrid=export(.65*probs+.35*other)
    return dict(copy=plain(qs),tree=pure,neural=export(other),symbolic=plain(symbolic)if prog else pure,
                hybrid=plain(symbolic)if prog else hybrid,shape=shape,program=bool(prog))
