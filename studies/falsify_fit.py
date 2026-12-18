"""Each real situation contributes the same mass, regardless of number of ties."""
import sys
import numpy as np
from forma import focus_fast as f,focus_correct as r,focus_confidence as c,apprentice as a
from forma.paths import *
from forma.mind import pack
from .focus_teacher import examples
from .focus_sources import LOCAL,OUT

def collect(part):
    policy=c.load_policy(LOCAL/"actions.npz")
    groups=[];x=[];y=[]
    for i,(_,__,rows)in enumerate(examples()):
        if i%4!=part or not 1<=len(rows[0][0])<=4:continue
        for j,(args,v)in enumerate(rows):
            seen=rows[:j]+rows[j+1:]
            ts,_=f.propose(seen,policy)
            hits=[int(a.same(c.experiment(t,args),v))for t in ts]
            if len(set(hits))!=2:continue
            groups.extend([3*i+j]*len(ts))
            x.extend(r.inputs(ts,seen,policy)[0]);y.extend(hits)
    pack(LOCAL/f"within-{part}.npz",x=x,y=y,g=groups)
    print(part,len(set(groups)),len(y))

def fit():
    from sklearn.linear_model import LogisticRegression
    files=[LOCAL/f"within-{i}.npz"for i in range(4)]
    x,y,g=[np.concatenate([np.load(f,allow_pickle=False)[k]for f in files])for k in ("x","y","g")]
    mean=x.mean(0);scale=1/np.maximum(x.std(0),.15)
    z=np.clip((x-mean)*scale,-3.,3.)
    u=[];v=[];w=[]
    for j in np.unique(g):
        a1=z[(g==j)&(y==1)];a0=z[(g==j)&(y==0)]
        diff=(a1[:,None,:]-a0[None,:,:]).reshape(-1,z.shape[1])
        u.extend(diff);u.extend(-diff)
        v.extend([1]*len(diff)+[0]*len(diff))
        w.extend([.5/len(diff)]*(2*len(diff)))
    model=LogisticRegression(C=.12,fit_intercept=False,max_iter=400).fit(u,v,sample_weight=w)
    dest=LOCAL/"within.npz"
    pack(dest,mean=mean,scale=scale,weights=model.coef_.ravel())
    print(seal(OUT/"within.json",dict(model=sha(dest),script=sha(__file__),runtime=sha(r.__file__),
        source=[sha(t)for t in files],tasks=len(set(g//3)),situations=len(set(g)),pairs=len(v)//2,
        contract=sha(HOME/"studies/FALSIFY.md"))))
if __name__=="__main__":fit()if sys.argv[1]=="fit"else collect(int(sys.argv[1]))
