"""Exact second moments of projected score derivatives over all supported plans."""
from relation import *
from dataclasses import dataclass
import contextlib
WIDTH=16
AFFINE=[(6,64),(3,80),(5,48)]

def directions():
    generator=torch.Generator().manual_seed(740771)
    return tuple((torch.randint(2,(k,h+1,WIDTH),generator=generator).double()*2-1)/math.sqrt(WIDTH)for k,h in AFFINE)

def heads(net):
    return [net.action[-1],net.condition[-1],net.select_count[-1]]
@contextlib.contextmanager
def watch(net):
    parts=[None,None,None]
    hooks=[]
    for j,h in enumerate(heads(net)):
        def record(layer,args,idx=j):
            parts[idx]=F.pad(args[0].detach().double(),(0,1),value=1.)
        hooks.append(h.register_forward_pre_hook(record))
    try:yield parts
    finally:
        for h in hooks:h.remove()

def embedding(parts,design):
    return tuple(torch.einsum('b...j,kjd->b...kd',a,w)for a,w in zip(parts,design,strict=True))

def mass(scores):
    z=scores.logsumexp(-1)
    if torch.isnan(z).any()or torch.isposinf(z).any():raise ValueError('bad mass')
    weight=(scores-torch.where(torch.isneginf(z),0.,z)[...,None]).exp()
    return z,weight

def outer(a):return a[...,None]*a[...,None,:]

@dataclass
class Moment:
    z:torch.Tensor
    u:torch.Tensor
    c:torch.Tensor
    def select(self,i):
        return Moment(self.z[:,i],self.u[:,i],self.c[:,i])
    def add(self,other):
        return Moment(self.z+other.z,self.u+other.u,self.c+other.c)
    def allow(self,x):
        self.z=self.z.masked_fill(~x,-torch.inf)
        return self

def mix(blocks):
    z,w=mass(torch.stack([a.z for a in blocks],-1))
    u=sum(w[...,j,None]*a.u for j,a in enumerate(blocks))
    c=sum(w[...,j,None,None]*(a.c+outer(a.u-u)) for j,a in enumerate(blocks))
    return Moment(z,u,c)

def locals_of(s,features,b):
    # Signals smaller than the reserved sentinel are never treated as legal readings.
    if any(not torch.isfinite(x).all() for x in (*s,*features)):raise ValueError('non-finite scores')
    a,v,h=[x.double()for x in s]
    if (h.abs()>1000).any():raise ValueError('unbounded count')
    a=a.masked_fill(a<=INF/2,-torch.inf)
    v=v.masked_fill(v<=INF/2,-torch.inf)
    if not torch.isfinite(a).any((1,2)).all():raise ValueError('no output field')
    d=features[0].shape[-1]
    aa,vv,hh=features
    z,p=mass(a)
    u=(p[...,None]*aa).sum(2)
    c=(p[...,None,None]*outer(aa-u[:,:,None])).sum(2)
    choice=Moment(z,u,c)
    field=b['ptr'][:,:,0]
    attr=torch.arange(a.shape[1])
    eligible=field[:,None,:]==attr[None,:,None]
    t=v[:,None].masked_fill(~eligible[:,:,:,None],-torch.inf)
    z,p=mass(t.flatten(2))
    w=vv.flatten(1,2)
    u=torch.bmm(p,w)
    c=torch.bmm(p,outer(w).flatten(2)).reshape(*u.shape,d)-outer(u)
    restriction=Moment(z,u,c)
    return choice,restriction,h,hh

def coefficients(scores,features,b):
    projection,condition,count,cc=locals_of(scores,features,b)
    base=projection.z
    total=2*(K+1)
    states=torch.arange(total);dim=features[0].shape[-1]
    size=(len(base),total)
    z=base.new_full(size,-torch.inf);z[:,0]=0.
    current=Moment(z,base.new_zeros((*size,dim)),base.new_zeros((*size,dim,dim)))
    bind=(states-1).clamp(min=0)
    prior=(states-(K+1)).clamp(min=0)
    for i in range(base.shape[1]):
        span=slice(i,i+1)
        choose=current.select(prior).add(projection.select(span)).allow(states>K)
        restrict=current.select(bind).add(condition.select(span)).allow(states%(K+1)>0)
        current=mix([current,choose,restrict])
    answer=current.select(slice(K+1,None))
    z,w=mass(answer.z+count)
    if not torch.isfinite(z).all():raise ValueError('impossible family')
    mean=answer.u+cc
    u=(w[...,None]*mean).sum(1)
    covariance=(w[...,None,None]*(answer.c+outer(mean-u[:,None]))).sum(1)
    return z,u,covariance

def update(precision,goal,candidates,rate):
    if not (rate>0. and np.isfinite(goal).all() and np.isfinite(candidates).all()):raise ValueError('invalid observation')
    inv=np.linalg.inv(precision)
    after=precision[None]+rate*candidates
    gain=np.einsum('ij,kji->k',goal,inv[None]-np.linalg.inv(after))
    assert np.isfinite(gain).all()and gain.min()>=-1.e-7
    winner=int(np.argmax(gain))
    return winner,after[winner],gain

def choose(old,all_candidates,goal,block_order):
    if len(set(block_order))!=len(all_candidates)or sorted(block_order)!=list(range(len(all_candidates))):raise ValueError('permutation')
    width=all_candidates.shape[-1]
    assert all_candidates.shape[-2]==width
    scale=float(np.trace(all_candidates,axis1=-1,axis2=-2).mean()/width)
    if not scale>0:raise ValueError('no curvature')
    info=np.eye(width)+old.mean(0)/scale
    target=goal.mean(0)/scale
    utility=lambda q:float(np.trace(target@np.linalg.inv(q)))
    initial=utility(info)
    winners=np.zeros(len(block_order),int)
    gained=0.
    rate=6./len(block_order)
    for i in block_order:
        k,info,gain=update(info,target,all_candidates[i]/scale,rate)
        winners[i]=k
        gained+=float(gain[k])
    final=utility(info)
    assert abs(initial-final-gained)<1.e-7
    return winners,dict(prior=initial,posterior=final,total_reduction=gained,scale=scale,
                        condition=float(np.linalg.cond(info)))
