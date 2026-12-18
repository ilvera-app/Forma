"""A compact readout of an outcome distribution from multiple sensory views.

The same tool can estimate several related responses. The comparison does
not need the candidate identity, the labels of its neighbours or the task
wording to run. No estimate becomes a requirement or an observed fact.
"""
from __future__ import annotations

import numpy as np
from forma.paths import require


def channel(x):
    v=np.asarray(x,dtype="d")
    require(2<=v.ndim<=3 and len(v)>0 and np.isfinite(v).all(),"Expected a batch of finite measurements")
    if v.ndim==2:v=v[:,None,:]
    return v


def transform(signals,d):
    blocks=[]
    for field in d["names"]:
        x=channel(signals[field])
        require(x.shape[1:]==d[field+".offset"].shape,"Another kind of observation")
        z=((x-d[field+".offset"])*d[field+".scale"]).clip(-6,6)
        blocks.append(z.reshape(len(z),-1)/np.sqrt(z.shape[1]*z.shape[2]))
    v=np.column_stack(blocks)/np.sqrt(len(blocks))
    require(np.isfinite(v).all(),"Unusable representation")
    return v


def standardize(signals,fields):
    d=dict(names=np.asarray(fields))
    for k in fields:
        x=channel(signals[k])
        dev=x.std(0)
        floor=np.maximum(1.e-6,dev.mean(-1,keepdims=True)*.4)
        d[k+".offset"]=x.mean(0)
        d[k+".scale"]=1./np.maximum(dev,floor)
    return d


def path(signals,fields,targets,values,bounds):
    """Fit linear projections with shared empirical axes and different damping."""
    d=standardize(signals,fields)
    x=transform(signals,d)
    require(len(x)==len(targets) and np.isfinite(targets).all(),"Unknown outcomes")
    d.update(center=targets.mean(0),upper=np.asarray(bounds))
    residual=targets-d["center"]
    if x.shape[1]>len(x):
        gram=x@x.T
        for strength in values:
            solve=np.linalg.solve(gram+np.eye(len(gram))*strength,residual)
            yield {**d,"beta":x.T@solve,"strength":np.asarray(strength)}
    else:
        gram=x.T@x
        for strength in values:
            solve=np.linalg.solve(gram+np.eye(len(gram))*strength,x.T@residual)
            yield {**d,"beta":solve,"strength":np.asarray(strength)}


def estimate(signals,d):
    return np.clip(d["center"]+transform(signals,d)@d["beta"],1.,d["upper"])
