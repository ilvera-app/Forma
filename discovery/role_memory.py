"""Consolidate in a growing coordinate system without sacrificing prior training wins."""
import numpy as np
from scipy import optimize
from .role_space import Roles

def decisions(scores,labels):
    return {i for i,(s,v)in enumerate(zip(scores,labels,strict=True))if len(s)and v[s.argmax()]}

def retain(previous,candidate,episodes):
    # Vocab grows monotonically with the replay corpus. Transfer old coefficients by identity.
    assert previous.vocab.keys()<=candidate.vocab.keys()
    base=np.zeros_like(candidate.weights)
    for k,j in previous.vocab.items():base[candidate.vocab[k]]=previous.weights[j]
    groups,labels=zip(*episodes)
    a=candidate.matrix(groups)
    idx=np.cumsum([0]+list(map(len,groups)))
    chunks=lambda w:np.split(a@w,idx[1:-1])
    before=chunks(base)
    winners=decisions(before,labels)
    pos,neg,threshold=[],[],[]
    for i in sorted(winners):
        j=before[i].argmax()
        for k,ok in enumerate(labels[i]):
            if ok:continue
            pos.append(idx[i]+j)
            neg.append(idx[i]+k)
            threshold.append(min(.01,.5*(before[i][j]-before[i][k])))
    if not pos:return 0,0
    h=a[pos]-a[neg]
    w=candidate.weights
    gap=np.asarray(threshold)-h@w
    initial=len(winners-decisions(chunks(w),labels))
    # Solve min ||delta||²/2 subject to H delta >= gap in the nonnegative dual.
    # Work on an expanding active set and verify the actual ranking after each solve.
    active=gap>0
    u=w
    for _ in range(24):
        if not active.any():break
        b=h[active]
        y=gap[active]
        def f(v):
            d=b.T@v
            return .5*(d@d)-v@y,b@d-y
        result=optimize.minimize(f,np.zeros(len(y)),jac=True,method="L-BFGS-B",bounds=[(0,None)]*len(y),
                                 options=dict(maxiter=400,ftol=1.e-13,gtol=1.e-10))
        u=w+b.T@result.x
        more=(h@u<np.asarray(threshold)-1.e-8)&~active
        if not more.any():break
        active|=more
    # Any numerical tie must preserve the true winner. Shrink toward the feasible prior.
    for _ in range(25):
        if not winners-decisions(chunks(u),labels):break
        u=.5*(u+base)
    if winners-decisions(chunks(u),labels):u=base
    candidate.weights=u
    return initial,float(np.linalg.norm(u-base))
