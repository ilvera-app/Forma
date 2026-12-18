"""A portable observation-to-prediction loop. No benchmark-specific functions."""
import numpy as np
from .inquiry_map import Code,investigate
from .coordinates import propose,infer

def freeze(v):
    return tuple(map(freeze,v))if isinstance(v,list)else v

def kernel(x,y):
    from sklearn.preprocessing import StandardScaler
    from sklearn.kernel_ridge import KernelRidge
    from sklearn.model_selection import GridSearchCV
    z=StandardScaler().fit(x)
    s=max(y.std(),1e-16)
    model=GridSearchCV(KernelRidge(kernel="rbf"),dict(alpha=[1e-7,.001,.1],gamma=[.002,.02,.2]),cv=3,n_jobs=1)
    fit=model.fit(z.transform(x),(y-y.mean())/s).best_estimator_
    return dict(mean=z.mean_.tolist(),scale=z.scale_.tolist(),gamma=float(fit.gamma),
        support=fit.X_fit_.tolist(),weights=(s*fit.dual_coef_).tolist(),bias=float(y.mean()))

def execute(plan,x):
    """Prediction after a JSON round trip. No optimization or new observations."""
    x=np.asarray(x,float)
    if "code"in plan:x=Code.load(plan["code"])(x)
    y=0.
    if "expression"in plan:y=infer(freeze(plan["expression"]),x)
    if "kernel"in plan:
        k=plan["kernel"]
        z=(x-k["mean"])/k["scale"]
        a=np.array(k["support"])
        dist=(z*z).sum(1)[:,None]+(a*a).sum(1)-2*z@a.T
        y=y+k["bias"]+np.exp(-k["gamma"]*np.maximum(0,dist))@k["weights"]
    return y

def portfolio(net,x,y,code):
    z=code(x)
    t=propose(net,z,y)["model"]
    return dict(raw=dict(kernel=kernel(x,y)),mapped=dict(kernel=kernel(z,y),code=code.export()),
        expression=dict(expression=t,code=code.export()),
        residual=dict(expression=t,code=code.export(),kernel=kernel(z,y-infer(t,z))))

def fit_code(net,x,y,code,info):
    if len(x)!=80 or np.shape(y)!=(80,)or not np.isfinite(x).all()or not np.isfinite(y).all():
        raise ValueError("Expected 80 finite observations with one real target each")
    first=portfolio(net,x[:60],y[:60],code)
    err={k:float(np.mean((execute(v,x[60:])-y[60:])**2))for k,v in first.items()}
    select=min(err,key=err.get) if info["supported"]else "raw"
    final=portfolio(net,x,y,code)
    return final[select],dict(**info,validation=err,choice=select),final

def learn(net,x,y,observe):
    """observe(mode, count) supplies paired measurements, never hidden factors."""
    code,info=investigate(observe)
    return fit_code(net,np.asarray(x,float),np.asarray(y,float),code,info)
