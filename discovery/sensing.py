"""Experimental probes around unexecuted alternatives. Never request the alternatives themselves."""
import numpy as np,itertools
from .relation_bank import local
from .relation_model import STATES
from forma.paths import require
def pack(x):return (x>0)@(1<<np.arange(x.shape[-1]))
def unpack(ids):return ((np.asarray(ids)[:,None]>>np.arange(12))&1)*2-1
def plan(x,q,budget,randomized=False):
    """Deduplicate neighbor queries, excluding every proposed action and the existing demonstrations."""
    forbidden=set(pack(np.vstack([x,q])))
    ids=pack(q)
    rng=np.random.default_rng(77449)
    requests=[]
    if not randomized:
        for size in (1,2,3):
            for mask in itertools.combinations(range(x.shape[1]),size):
                flip=sum(1<<int(i)for i in mask)
                requests.extend(ids^flip)
            if len(set(requests)-forbidden)>=budget:break
    requests.extend(rng.permutation(4096))
    result=list(dict.fromkeys(int(a)for a in requests if a not in forbidden))[:budget]
    require(len(result)==budget,"budget")
    return unpack(result)
def interpolate(x,z,q):
    # For each missing bit, estimate how reliable a neighbor is by observing the
    # same intervention in other contexts. Estimate agreement locally and globally.
    ix=pack(x)
    iq=pack(q)
    table=np.zeros((4096,8))
    table[ix]=z
    masks=1<<np.arange(12)
    around=table[ix[:,None]^masks]
    cross=z[:,None,:]*around
    dist=np.bitwise_count((iq[:,None]^ix).astype(np.uint16))
    weight=np.exp(-1.6*dist)
    numerator=np.einsum("qn,nji->qji",weight,cross)
    denom=np.einsum("qn,nji->qji",weight,abs(cross))
    global0=cross.sum(0)/(abs(cross).sum(0)+1.)
    reliability=(numerator+.5*global0+.12)/(denom+.65)
    neighbors=table[iq[:,None]^masks]
    # The random control has fewer immediate neighbors. Fall back on kernel interpolation.
    raw=(weight@z)/(weight.sum(1,keepdims=True)+1e-8)
    local_sum=(neighbors*reliability).sum(1)
    support=abs(neighbors*reliability).sum(1)
    return (local_sum+raw)/(support+1.)
def decide(x,z,r,q,base,ask,budget,randomized):
    probes=plan(x,q,budget,randomized)
    effect=ask(probes)
    estimated=interpolate(np.vstack([x,probes]),np.vstack([z,effect]),q)
    trust=abs(estimated).mean(1)
    value=((1+local(z,r,STATES)[0])*.5).prod(1)
    energy=(np.arctanh(np.clip(estimated,-.995,.995))*2.)@STATES.T
    weights=np.exp(energy-energy.max(1,keepdims=True))
    prediction=weights@value/weights.sum(1)
    # High-confidence base decisions stay untouched.
    p=np.asarray(base)
    uncertainty=1.-np.clip(np.ptp(p),0,1)
    mix=trust*uncertainty
    rank=p*(1.-mix)+mix*prediction
    return dict(pick=int(rank.argmax()),sense_only=int(prediction.argmax()),effect=np.where(estimated>0,1,-1).tolist())
