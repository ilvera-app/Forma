"""A small decision model learned from sets of competing possibilities.

This estimates preferences *conditional on the list*. It never exposes a
softmax as the probability of satisfying an unseen requirement.
"""
from __future__ import annotations

import numpy as np
from .paths import sha,require
from .mind import features,pack


class Preference:
    def __init__(self,file=None,*,coefficients=None):
        if file is not None:
            with np.load(file,allow_pickle=False)as data:
                coefficients={k:data[k]for k in data.files}
            self.identity=sha(file)
        self.w=coefficients
        require(set(self.w)=={"direction","mean","inverse"}and
                all(x.shape==(176,)and np.isfinite(x).all() for x in self.w.values()),"Invalid map")

    def read(self,x):
        view=np.clip((features(x)-self.w["mean"])*self.w["inverse"],-6,6)
        return view@self.w["direction"]

    def save(self,file):
        pack(file,**self.w)


def conditioned(lessons,regularization=(.20,.04,.008),steps=110):
    """Learn a monotonic linear score. Compare only within the observed situation."""
    from scipy.optimize import minimize
    from .learn import flatten
    import time
    x,y,index=flatten(lessons)
    require(np.isfinite(x).all()and np.isfinite(y).all()and min(np.diff(index))>=1,"Incomplete sets")
    offset=index[:-1]
    weight=np.array([v.scale for v in lessons],dtype="d")
    n=np.diff(index)
    group=np.repeat(np.arange(len(n)),n)
    truth=y.astype("d")
    total=np.add.reduceat(truth,offset)
    require((total>0).all()and (total<n).all(),"Conditional decisions need both kinds of observation")
    target=truth/total[group]
    weight/=weight.sum()
    mean=x.mean(0,dtype="d").astype("f")
    inverse=1/np.maximum(x.std(0,dtype="d").astype("f"),.14)
    x-=mean
    x*=inverse
    np.clip(x,-6,6,out=x)
    active=weight[group]
    def obj(w):
        logits=(x@w.astype("f")).astype("d")
        logits-=np.maximum.reduceat(logits,offset)[group]
        probs=np.exp(logits)
        sums=np.add.reduceat(probs,offset)
        predicted=probs/sums[group]
        residual=active*(predicted-target)
        cross=np.sum(weight*(np.log(sums)-np.add.reduceat(logits*target,offset)))
        return cross+.5*l2*(w@w),(x.T@residual.astype("f")).astype("d")+l2*w
    direction=np.zeros(x.shape[1],dtype="d")
    for l2 in regularization:
        require(l2>0,"Positive smoothing required")
        start=time.perf_counter()
        before=float(obj(direction)[0])
        res=minimize(obj,direction,jac=True,method="L-BFGS-B",options=dict(ftol=5.e-8,maxiter=steps,gtol=1.e-5))
        direction=res.x
        stats=dict(groups=len(set(t.group for t in lessons)),size=len(y),scenarios=len(n),
                   initial=before,loss=float(res.fun),l2=l2,iterations=int(res.nit),converged=bool(res.success),
                   gradient=float(np.linalg.norm(res.jac)),seconds=time.perf_counter()-start)
        require(np.isfinite(res.fun)and res.fun<=before+1.e-6,"Preference descent failed")
        yield Preference(coefficients=dict(mean=mean,inverse=inverse,direction=direction.astype("f"))),stats
