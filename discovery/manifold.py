"""Learn a nonlinear observation map by extracting shared low rank variation."""
import numpy as np
from scipy.optimize import minimize
from .coordinates import encoding,orient,propose,infer
from .dimension_mind import conventional

def lifts(z):
    return np.stack([z*np.tanh(z/f)**2 for f in (.35,.8,1.6,3.2)],axis=-1)

def calibrate(pairs):
    a,b=pairs
    x=np.vstack([a,b])
    scale=np.maximum(1e-8,np.sqrt((x*x).mean(0)))
    z=x/scale
    h=lifts(z)
    # Estimate intrinsic rank from the spectral gap of observed changes.
    s=np.linalg.svd((b-a)/scale,compute_uv=False)
    rank=1+int(np.argmax(s[:-1]/np.maximum(s[1:],1e-9)))
    def objective(flat):
        w=flat.reshape(h.shape[1:])
        v=z+(h*w).sum(2)
        std=np.maximum(np.sqrt((v*v).mean(0)),1e-8)
        u=v/std
        _,_,r=np.linalg.svd(u,full_matrices=False)
        error=u-(u@r[:rank].T)@r[:rank]
        penalty=.00025
        grad=(error-u*(u*error).mean(0))/std
        return float((error**2).sum()/len(z)+penalty*(flat@flat)),2*((h*grad[:,:,None]).mean(0).ravel()+penalty*flat)
    fit=minimize(objective,np.zeros(h.shape[1]*h.shape[2]),jac=True,method="L-BFGS-B",
        bounds=[(-.8,.8)]*(h.shape[1]*h.shape[2]),options=dict(maxiter=120,ftol=1e-12))
    w=fit.x.reshape(h.shape[1:])
    def transform(x):
        z=x/scale
        return (z+(lifts(z)*w).sum(2))*scale
    changes=transform(b)-transform(a)
    axes=np.linalg.svd(changes,full_matrices=False)[2][:rank].T
    aa,bb=transform(a)@axes,transform(b)@axes
    base=axes@encoding((aa,bb))
    return lambda x:transform(x)@base,dict(rank=rank,scale=scale.tolist(),weights=w.tolist(),matrix=base.tolist())

def kernel(x,y,q):
    # Same cross-validated RBF family as the conventional benchmark.
    from sklearn.preprocessing import StandardScaler
    from sklearn.kernel_ridge import KernelRidge
    from sklearn.model_selection import GridSearchCV
    z=StandardScaler().fit(x)
    s=max(y.std(),1e-16)
    model=GridSearchCV(KernelRidge(kernel="rbf"),dict(alpha=[1e-7,.001,.1],gamma=[.002,.02,.2]),cv=3,n_jobs=1)
    return y.mean()+s*model.fit(z.transform(x),(y-y.mean())/s).predict(z.transform(q))

def forecast(net,pairs,x,y,q):
    feature,info=calibrate(pairs)
    linear=encoding(pairs)
    coords=feature(x)
    norm=orient(np.eye(coords.shape[1]),coords[:60])
    xx=coords@norm
    qq=feature(q)@norm
    info["norm"]=norm.tolist()
    # Reserve twenty labels to compare an existing predictor, transformed
    # predictors, and corrections to the symbolic proposal.
    def options(n,query,mapped):
        t=propose(net,xx[:n],y[:n])["model"]
        base=infer(t,mapped)
        gap=y[:n]-infer(t,xx[:n])
        return dict(raw=kernel(x[:n],y[:n],query),
            linear=kernel(x[:n]@linear,y[:n],query@linear),
            mapped=kernel(xx[:n],y[:n],mapped),
            expression=base,
            residual=base+kernel(xx[:n],gap,mapped))
    test=options(60,x[60:],xx[60:])
    err={k:float(np.mean((v-y[60:])**2))for k,v in test.items()}
    choice=min(err,key=err.get)
    final=options(80,q,qq)
    final["combined"]=final[choice]
    return final,dict(**info,choice=choice),feature(q),q@linear
