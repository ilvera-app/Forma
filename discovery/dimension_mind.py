"""Learned policy for model selection, targeted observation and revision."""
import time
import numpy as np
from .dimensions import candidates, predict, size, logerr, loss

def train_network(samples):
    from sklearn.neural_network import MLPRegressor
    x,y=map(np.asarray,zip(*samples))
    center=x.mean(0)
    scale=x.std(0)+1e-5
    net=MLPRegressor(hidden_layer_sizes=(24,12),activation="tanh",max_iter=240,early_stopping=True,
                     alpha=.1,random_state=84).fit((x-center)/scale,y)
    return dict(mean=center.tolist(),std=scale.tolist(),
       layers=[(a.tolist(),b.tolist())for a,b in zip(net.coefs_,net.intercepts_)])

def rank(net,records):
    f=np.array([r[1]for r in records])
    v=(f-net["mean"])/net["std"]
    for i,(w,b)in enumerate(net["layers"]):
        v=v@w+b
        if i+1<len(net["layers"]):v=np.tanh(v)
    # Learned estimate of the validation-to-transfer gap, capped at one decade.
    return np.array([r[0]for r in records])+.65*np.clip(v[:,0],-1,1)

def lessons(x,y,q,target):
    rec,m,s=candidates(x,y)
    return [(features,float(np.clip(logerr(loss(predict(t,q,m,s),target,s))-features[1],-2,2)))
          for _,features,t in rec]

def inquire(net,x,y,pool):
    rec,m,s=candidates(x,y)
    scores=rank(net,rec)
    order=np.argsort(scores)
    t=rec[order[0]][2]
    forecasts=np.array([predict(rec[i][2],pool,m,s)for i in order[:10]])
    width=np.std(forecasts,axis=0)/s
    z=(pool-x.mean(0))/(x.std(0)+1e-12)
    d=np.full(len(z),np.inf)
    picks=[]
    utility=np.log1p(np.minimum(5.,width/(np.median(width)+1e-12)))+.2
    for _ in range(20):
        k=int(np.argmax(utility*np.minimum(d,4)))
        picks.append(k)
        d=np.minimum(d,np.linalg.norm(z-z[k],axis=1))
        d[picks]=-1
    return np.array(picks), (t,m,s)

def revise(net,x,y,extra,target,incumbent):
    # Keep half the new observations and ten original rows out of search.
    xx=np.vstack([x[:50],extra[:10],x[50:],extra[10:]])
    yy=np.r_[y[:50],target[:10],y[50:],target[10:]]
    rec,m,s=candidates(xx,yy)
    scores=rank(net,rec)
    j=int(np.argmin(scores))
    new=rec[j][2],m,s
    def audit(model):
        t,c,w=model
        return float(logerr(loss(predict(t,extra[10:],c,w),target[10:],s))+.003*size(t))
    picked=incumbent if audit(incumbent)<audit(new) else new
    return dict(simple=next((t,m,s)for _,f,t in rec if f[5]==0),
        shallow=next((t,m,s)for _,f,t in rec if f[5]<=1),recursive=(rec[0][2],m,s),
        learned=new,revised=picked),dict(count=len(rec),changed=bool(picked!=incumbent),
        confidence=float(scores[j]),level=rec[j][1][5])

def conventional(x,y,q):
    from sklearn.ensemble import ExtraTreesRegressor
    from sklearn.preprocessing import StandardScaler,PolynomialFeatures
    from sklearn.linear_model import RidgeCV
    from sklearn.kernel_ridge import KernelRidge
    from sklearn.model_selection import GridSearchCV
    z=StandardScaler().fit(x)
    a,b=z.transform(x),z.transform(q)
    m=y.mean()
    s=max(y.std(),1e-20)
    v=(y-m)/s
    out={}
    for deg in [1,2,3]:
        poly=PolynomialFeatures(deg,include_bias=False)
        model=RidgeCV(alphas=[1e-9,1e-6,.001,.1,1,10,100]).fit(poly.fit_transform(a),v)
        out["ridge"+str(deg)]=m+s*model.predict(poly.transform(b))
    trees=ExtraTreesRegressor(n_estimators=64,random_state=1,n_jobs=1).fit(a,v)
    out["trees"]=m+s*trees.predict(b)
    model=GridSearchCV(KernelRidge(kernel="rbf"),dict(alpha=[1e-7,.001,.1],gamma=[.002,.02,.2]),cv=3,n_jobs=1)
    out["kernel"]=m+s*model.fit(a,v).predict(b)
    return out

def reason(net,x,y,pool,ask,q):
    # The unseen evaluation points q enter prediction only, after selection.
    begin=time.perf_counter()
    active,inc=inquire(net,x,y,pool)
    result={}
    plans={}
    stats={}
    for name,picks in [("active",active),("random",np.arange(20))]:
        extra=pool[picks]
        target=ask(name,picks)
        models,meta=revise(net,x,y,extra,target,inc)
        stats[name]=meta
        for arm,model in models.items():
            plans[name+"_"+arm]=model
        if name=="active":
            elapsed=time.perf_counter()-begin
            active_train=np.vstack([x,extra]),np.r_[y,target]
        else:train=np.vstack([x,extra]),np.r_[y,target]
    plans["initial"]=inc
    for name,(t,m,s) in plans.items():
        result[name]=predict(t,q,m,s)
    t,m,s=plans["active_revised"]
    start=time.perf_counter()
    for _ in range(30):predict(t,q,m,s)
    stats.update(search_ms=elapsed*1000,replay_ms=(time.perf_counter()-start)*1000/30,
                 size=size(t),inputs=x.shape[1])
    result.update(conventional(*train,q))
    result.update({"active_"+k:v for k,v in conventional(*active_train,q).items()})
    return result,plans,stats
