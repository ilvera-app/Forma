"""Evidence-consistent simulations. No evaluator or environment imports."""
from functools import lru_cache
import itertools,math
import numpy as np
import torch
from .concept_policy import form
from .concept_joint import read_logits
from .concept_agent import tensor
from .reason import SUP
from forma.paths import require

@lru_cache(maxsize=8)
def vocabulary(d):
    # Reuse the structural core's hypotheses, allow two larger supports.
    masks=[sum(1<<j for j in v)for v in SUP if max(v)<d]
    masks+=[sum(1<<j for j in v)for k in (5,6)for v in itertools.combinations(range(d),k)]
    masks=np.array(masks,dtype=np.int32)
    width=np.array([int(m).bit_count()for m in masks])
    bits=((masks[:,None]>>np.arange(d))&1)
    return masks,width,bits

def codes(x):
    return ((x>0).astype(np.int32)@(1<<np.arange(x.shape[-1]))).astype(np.int32)

def alternatives(x,y,credit,rng,w,use_prior):
    # Two observations with different answers impose a disjunction over
    # their differing input coordinates. Discard masks violating any clause.
    n,d=x.shape
    masks,width,bits=vocabulary(d)
    states=codes(x)
    result=[]
    for j in range(y.shape[1]):
        target=y[:,j]>0
        diff=(states[target,None]^states[~target][None,:]).ravel()
        require(not np.any(diff==0),"contradictory evidence")
        if not len(diff):
            result.append(np.zeros(w,dtype=int));continue
        possible=np.arange(len(masks))
        for delta in np.unique(diff):
            possible=possible[(masks[possible]&delta)!=0]
            if not len(possible):break
        if not len(possible):
            result.append(np.full(w,(1<<d)-1,dtype=int));continue
        k=width[possible].min()
        possible=possible[width[possible]<=k+1]
        # Prior favors short programs. Penalize cases with many unmatched
        # cells and reward roles supported by learned attention.
        score=-2.9*(width[possible]-k).astype(float)
        if use_prior:
            logits=np.log(.15+d*credit[j])
            score+=1.4*(bits[possible]@logits)
        weights=np.exp(score-score.max())
        picks=rng.choice(possible,w,p=weights/weights.sum())
        result.append(masks[picks])
    return np.stack(result,axis=1)

@lru_cache(maxsize=12)
def counting(d):
    return np.array([i.bit_count()for i in range(1<<d)],dtype=np.uint8)

class Program:
    """A lazily materialized rule. Identical projected inputs in a world use
    the same random variable, including calls made at different times."""
    def __init__(self,x,y,mask,rng):
        self.x=x
        self.y=y
        self.ids=codes(x)
        self.mask=mask
        self.seeds=rng.integers(1,2**31,size=mask.shape,dtype=np.int64)
        self.count=counting(x.shape[1])
        self.weights=np.array([.22**k for k in range(x.shape[1]+1)],np.float32)
        self.w=len(mask)
        self.k=y.shape[1]
    def __call__(self,states):
        # states [worlds, queries]. No per-call resampling.
        out=np.zeros(states.shape+(self.k,),np.float32)
        for j in range(self.k):
            m=self.mask[:,j,None]
            code=states&m
            # Compute the interpolant just once for every observed (mask,cell).
            key=(m.astype(np.int64)<<12)+code
            ids,idx=np.unique(key.ravel(),return_inverse=True)
            dist=self.count[((ids[:,None]>>12)&(ids[:,None]^self.ids[None,:]))]
            coeff=self.weights[dist]
            nearest=dist.argmin(1)
            p=.5+.5*(coeff@self.y[:,j])/(.12+coeff.sum(1))
            p=np.where(dist.min(1)==0,(self.y[nearest,j]+1)/2,p)
            prob=p[idx].reshape(states.shape)
            z=(code.astype(np.int64)+self.seeds[:,j,None])&0xffffffff
            for _ in range(2):z=(((z>>16)^z)*0x45d9f3b)&0xffffffff
            uniform=((z>>16)^z)/4294967296.
            out[:,:,j]=np.where(uniform<prob,1.,-1.)
        return out

@torch.inference_mode()
def compile_views(model,x,y,r,start,actions):
    a,b,c=map(tensor,[x[None],y[None],r[None]])
    fx=form(model,a,b)
    fr=form(model,b,c)
    states=np.concatenate([np.broadcast_to(start,(len(actions),len(start))),actions],1)
    first=tensor(states[None])
    mid=torch.tanh(read_logits(model,fx,first)/2)
    keep=read_logits(model,fr,mid).sigmoid()[0,:,1]
    k=len(actions)
    second=torch.cat([mid[0].repeat_interleave(k,0),tensor(actions).repeat(k,1)],1)[None]
    end=torch.tanh(read_logits(model,fx,second)/2)
    goal=read_logits(model,fr,end).sigmoid()[0]
    prior=(keep.repeat_interleave(k)*goal.prod(1)).numpy()
    return states,prior,fx[0][-1].mean(-1).numpy(),fr[0][-1].mean(-1).numpy()

def simulate(x,y,r,actions,states,weights,seed,w=64,prior=True):
    rng=np.random.default_rng(seed)
    tx=alternatives(x,y,weights[0],rng,w,prior)
    tr=alternatives(y,r,weights[1],rng,w,prior)
    effect=Program(x,y,tx,rng); utility=Program(y,r,tr,rng)
    # Prove every sampled program matches every transition and judgment it saw.
    for f,obs,want in [(effect,x,y),(utility,y,r)]:
        require(bool((f(np.broadcast_to(codes(obs),(w,len(obs))))==want[None]).all()),"forgot evidence")
    k=len(actions)
    mid=effect(np.broadcast_to(codes(states),(w,k)))
    preserved=utility(codes(mid))[:,:,1]>0
    src=np.repeat(codes(mid),k,1)|(np.tile(codes(actions),k)[None]<<y.shape[1])
    final=effect(src)
    ratings=utility(codes(final))>0
    valid=np.repeat(preserved,k,1)&ratings[:,:,1]
    solved=valid&ratings[:,:,0]
    # Destroy the linkage between the first and second steps without
    # altering either set of sampled functions.
    shuffled=utility(codes(effect(np.roll(src,1,axis=0))))>0
    mixed=shuffled.all(2)&np.roll(np.repeat(preserved,k,1),1,axis=0)
    return dict(vote=solved.mean(0),safe=valid.mean(0),want=ratings[:,:,0].mean(0),
        mixed=mixed.mean(0),lower=solved[:w//2].mean(0),size=float(np.mean(counting(x.shape[1])[tx])),
        diversity=float(np.mean([len(np.unique(v))for v in tx.T])))

def propose(model,x,y,r,start,actions,seed,w=64):
    states,prior,cx,cr=compile_views(model,x,y,r,start,actions)
    pure=simulate(x,y,r,actions,states,(cx,cr),seed,w,False)
    worlds=simulate(x,y,r,actions,states,(cx,cr),seed,w,True)
    p=worlds["vote"]
    score=.65*p+.35*prior
    arms=dict(neural=prior,symbolic=pure["vote"],linked=p,mixed=worlds["mixed"],
              independent=worlds["want"]*worlds["safe"],hybrid=score,
              mixed_blend=.65*worlds["mixed"]+.35*prior,
              cautious=score-.45*(1-worlds["safe"]))
    features=np.stack([prior,p,pure["vote"],worlds["safe"],worlds["want"],worlds["mixed"],
        np.abs(prior-p),np.abs(p-worlds["lower"]),np.abs(p-pure["vote"]),
        np.full_like(p,worlds["size"]/x.shape[1]),np.full_like(p,worlds["diversity"]/w)],1)
    return arms,features
