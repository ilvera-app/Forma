"""All consumers receive answer-free candidate sets and a private observation history."""
from .concept_fit import *
from functools import lru_cache
import numpy as np

@lru_cache(maxsize=6)
def net(tag):
    return load_model(0 if tag=="flat"else 3,int(tag[1:])if tag.startswith("s")else STEPS)
def tensor(x):
    return torch.as_tensor(np.asarray(x),dtype=torch.float32)
@torch.inference_mode()
def neural(m,x,y,q):
    b,n,d=x.shape
    k=y.shape[-1]
    # Channel exchangeability. Reuse exactly the same weights on each requested output.
    a=tensor(x).repeat_interleave(k,0)
    v=tensor(y).transpose(1,2).reshape(-1,n)
    u=tensor(q).repeat_interleave(k,0)
    parts=[]
    size=max(1,18000//(n*u.shape[1]))
    for j in range(0,len(a),size):
        parts.append(m(a[j:j+size],v[j:j+size],u[j:j+size]).sigmoid())
    return torch.cat(parts).reshape(b,k,-1).transpose(1,2).numpy()

def predict(tag,x,y,q):
    b,n,d=x.shape
    if isinstance(tag,World):return neural(tag,x,y,q)
    if tag in ("net","flat")or tag.startswith("s"):return neural(net(tag),x,y,q)
    x,y,q=[np.asarray(z,dtype=float)for z in (x,y,q)]
    if tag=="forest":
        from sklearn.ensemble import ExtraTreesRegressor
        out=[]
        for a,v,u in zip(x,y,q):
            forest=ExtraTreesRegressor(n_estimators=48,random_state=123,n_jobs=1,max_features=1.)
            forest.fit(a,v[:,0]if v.shape[1]==1 else v)
            out.append(forest.predict(u).reshape(len(u),-1))
        z=np.stack(out)
    elif tag=="near":
        sim=q@x.swapaxes(-1,-2)
        weights=np.exp((sim-sim.max(-1,keepdims=True))*.9)
        z=(weights/weights.sum(-1,keepdims=True))@y
    elif tag=="prior":
        z=np.broadcast_to(y.mean(1,keepdims=True),(b,q.shape[1],y.shape[-1]))
    else:
        def kernel(u):
            a=u@x.swapaxes(-1,-2)/d
            return .3+a+(.6*a**2+.25*a**3 if tag=="kernel"else 0)
        z=kernel(q)@np.linalg.solve(kernel(x)+np.eye(n)*.08,y)
    return np.clip(.5+.5*z,.001,.999)

def decide(tag,x,y,options,demos,preferences):
    # All arguments are signed except predicted probabilities. No candidate consequences are supplied.
    state=predict(tag,x,y,options)
    # Pass a mean estimate into the learned preference model. This approximation
    # discards output correlations and is challenged by the held-out joint goal.
    want=predict(tag,demos,preferences,2*state-1)
    merit=want.prod(axis=-1)
    choices=merit.argmax(axis=-1)
    return state,want,choices

class Learner:
    """Self-supervised adaptation on observed transitions and demonstrations only."""
    def __init__(self,replay=True):
        self.model=load_model()
        self.opt=torch.optim.AdamW(self.model.parameters(),lr=0.00015)
        self.bank=[]
        self.rng=np.random.default_rng(744)
        self.replay=replay
        self.spent=0
    def observe(self,x,y,steps=6):
        # Store entire events. Each update hides one observation and challenges
        # the previous prediction using a real outcome rather than its own label.
        b,n,d=x.shape
        self.bank.append((np.array(x),np.array(y)))
        if len(self.bank)>16:self.bank.pop(0)
        for j in range(steps):
            sample=[self.bank[-1]]
            if self.replay and len(self.bank)>1:
                sample.extend(self.bank[int(idx)]for idx in self.rng.integers(len(self.bank)-1,size=2))
            train=np.concatenate([a for a,v in sample])
            labels=np.concatenate([v for a,v in sample])
            selection=self.rng.integers(len(train),size=96)
            rows=train[selection]
            targets=labels[selection,:,self.rng.integers(labels.shape[-1],size=len(selection))]
            order=self.rng.permutation(n)
            p=self.model(tensor(rows[:,order[:-1]]),tensor(targets[:,order[:-1]]),tensor(rows[:,order[-1:]]))
            loss=F.softplus(-p[:,0]*tensor(targets[:,order[-1]])).mean()
            self.opt.zero_grad(set_to_none=True)
            loss.backward()
            nn.utils.clip_grad_norm_(self.model.parameters(),.5)
            self.opt.step()
            self.spent+=96
