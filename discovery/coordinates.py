"""Build an encoder from simultaneous changes. No argument count or reference axes."""
import numpy as np
from .dimension_mind import candidates,rank,predict
from .dimensions import size,loss,logerr

def encoding(pairs,method="events"):
    a,b=pairs
    v=b-a
    if method=="raw":return np.eye(v.shape[1])
    readings=np.vstack([a,b])
    # Infer effective dimension. Deviations beyond the gap can be noise.
    _,s,r=np.linalg.svd(readings,full_matrices=False)
    count=max(1,int(sum(s>.008*s[0])))
    axes=r[:count].T
    if method=="pca":return axes
    if method=="ica":
        from sklearn.decomposition import FastICA
        ica=FastICA(n_components=count,random_state=8,max_iter=1500,tol=.0002)
        return ica.fit(readings).components_.T
    if method=="shuffled":
        v=b[np.random.default_rng(180).permutation(len(b))]-a
    project=v@axes
    mag=np.linalg.norm(project,axis=1)
    dirs=project[mag>np.quantile(mag,.2)]
    if not len(dirs):return axes
    dirs=dirs/np.maximum(np.linalg.norm(dirs,axis=1,keepdims=True),1e-14)
    # Parallel observations count as repeated evidence even with reversed sign.
    parallel=abs(dirs@dirs.T)
    affinity=np.exp(-np.maximum(0,1-parallel)/.001)
    evidence=affinity.sum(1)
    learned=[]
    for _ in range(count):
        unexplained=dirs
        if learned:
            q=np.linalg.qr(np.array(learned).T)[0]
            unexplained=dirs-(dirs@q)@q.T
        utility=evidence*np.minimum(1,np.linalg.norm(unexplained,axis=1)*3)
        best=int(utility.argmax())
        if utility[best]<1.5:return axes
        group=dirs[parallel[best]>.999]
        learned.append(np.linalg.svd(group,full_matrices=False)[2][0])
        evidence[parallel[best]>.99]=0
    mixing=np.array(learned)
    if np.linalg.cond(mixing)>100:return axes
    return axes@np.linalg.pinv(mixing)

def orient(basis,x):
    z=x@basis
    sign=np.where(z.mean(0)<0,-1.,1.)
    return basis*sign/np.maximum(np.sqrt((z*z).mean(0)),1e-10)

def propose(net,x,y):
    rec,m,s=candidates(x,y)
    scores=rank(net,rec)
    i=int(scores.argmin())
    return dict(model=(rec[i][2],m,s),blind=(rec[0][2],m,s),
      shallow=(next(t for _,f,t in rec if f[5]<=1),m,s),
      count=len(rec),score=float(scores[i]))

def infer(model,x):
    t,m,s=model
    return predict(t,x,m,s)

def audit(model,x,y,scale):
    return float(logerr(loss(infer(model,x),y,scale))+.003*size(model[0]))

def solve(net,initial,later,x,y,q):
    # The incumbent coding basis is frozen. A new basis must earn reuse.
    from .dimension_mind import conventional
    outputs={}
    proposals={}
    models={}
    validation={}
    encoders={}
    for arm in ["raw","pca","ica","shuffled","events","frozen"]:
        b=orient(encoding(initial if arm=="frozen"else later,
            "events" if arm=="frozen"else arm),x[:64])
        item=propose(net,x[:64]@b,y[:64])
        t=item["model"]
        validation[arm]=audit(t,x[64:]@b,y[64:],y[:64].std()+1e-20)
        encoders[arm]=b
        models[arm]=t
        if arm=="events":
            proposals["shallow"]=item["shallow"]
            proposals["untrained"]=item["blind"]
    choice=min(validation,key=validation.get)
    for k,t in models.items():
        outputs[k]=infer(t,q@encoders[k])
    for k,t in proposals.items():outputs[k]=infer(t,q@encoders["events"])
    outputs["adaptive"]=outputs[choice]
    for k in ["raw","events"]:
        b=encoders[k]
        other=conventional(x@b,y,q@b)
        outputs[k+"_kernel"]=other["kernel"]
        outputs[k+"_cubic"]=other["ridge3"]
    return outputs,dict(encoder=encoders["events"].tolist(),selected=choice,scores=validation,
        plan=models["events"],chosen_model=models[choice],chosen_basis=encoders[choice].tolist())
