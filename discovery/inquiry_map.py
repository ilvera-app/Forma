"""Learn a nonlinear code without target labels. Persist only fitted coefficients."""
from dataclasses import dataclass
import numpy as np
from scipy.optimize import minimize
from .coordinates import encoding

def features(z):
    h=np.stack([np.tanh(z/f)for f in (.45,1.,2.,4.)],axis=2)
    return np.concatenate([z[:,:,None]*h*h,z[:,:,None]*h],axis=2)

@dataclass
class Code:
    mean: np.ndarray
    scale: np.ndarray
    weights: np.ndarray
    decoder: np.ndarray
    def __call__(self,x):
        z=(np.asarray(x)-self.mean)/self.scale
        return (z+(features(z)*self.weights).sum(2))@self.decoder
    def export(self):
        return {k:v.tolist()for k,v in vars(self).items()}
    @classmethod
    def load(cls,params):
        return cls(**{k:np.asarray(v,float) for k,v in params.items()})

def join(pairs):
    return tuple(np.vstack(blocks)for blocks in zip(*pairs))

def train(pairs):
    a,b=pairs
    x=np.vstack(pairs)
    mu=x.mean(0)
    scale=np.maximum(1e-8,x.std(0))
    z=(x-mu)/scale
    h=features(z)
    h-=h.mean(0)
    s=np.linalg.svd((b-a)/scale,compute_uv=False)
    rank=1+int(np.argmax(s[:-1]/np.maximum(s[1:],1e-9)))
    def objective(flat):
        w=flat.reshape(h.shape[1:])
        v=z+(h*w).sum(2)
        std=np.maximum(np.sqrt((v*v).mean(0)),1e-8)
        u=v/std
        _,_,r=np.linalg.svd(u,full_matrices=False)
        error=u-(u@r[:rank].T)@r[:rank]
        grad=(error-u*(u*error).mean(0))/std
        penalty=.00035
        return float((error**2).sum()/len(z)+penalty*(flat@flat)),2*((h*grad[:,:,None]).mean(0).ravel()+penalty*flat)
    fit=minimize(objective,np.zeros(h.shape[1]*h.shape[2]),jac=True,method="L-BFGS-B",
        bounds=[(-.65,.65)]*(h.shape[1]*h.shape[2]),options=dict(maxiter=120,ftol=1e-11))
    w=fit.x.reshape(h.shape[1:])
    v=z+(h*w).sum(2)
    delta=v[len(a):]-v[:len(a)]
    axes=np.linalg.svd(delta,full_matrices=False)[2][:rank].T
    return Code(mu,scale,w,axes)

def align(code,pairs):
    a,b=pairs
    z=code(b)-code(a)
    return Code(code.mean,code.scale,code.weights,code.decoder@encoding((-z/2,z/2)))

def evidence(code,pairs):
    """Repeated parallel changes are predictive only when several directions recur."""
    a,b=pairs
    v=code(b)-code(a)
    magnitude=np.linalg.norm(v,axis=1)
    v=v[magnitude>max(1e-8,np.quantile(magnitude,.15))]
    if len(v)<4:return 0.
    z=v/np.linalg.norm(v,axis=1,keepdims=True)
    similarity=abs(z@z.T)
    np.fill_diagonal(similarity,0)
    recurrence=np.exp(-np.maximum(0,1-similarity.max(1))/.0006).mean()
    s=np.linalg.svd(z,compute_uv=False)
    return float(recurrence*min(1.,s[-1]/s[0]*3))

def investigate(observe):
    """Four unnamed experimental modes, 120 observations total."""
    pilot=[observe(i,12)for i in range(4)]
    initial=train(join(pilot))
    scores=[evidence(initial,p)for p in pilot]
    selected=int(np.argmax(scores))
    later=observe(selected,72)
    pairs=join(pilot+[later])
    encoder=train(pairs)
    confirmation=evidence(encoder,later)
    result=align(encoder,join([pilot[selected],later]))
    return result,dict(selected=selected,trial=scores,confirmation=confirmation,
                       supported=bool(confirmation>.5))
