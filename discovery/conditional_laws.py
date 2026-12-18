"""Latent shared context and sparse Boolean dependence, estimated from observations only.
Treat every bit as a possible parent and every output as a possible consequence.
"""
import numpy as np
from functools import lru_cache
from itertools import combinations
from .relation_bank import subsets,normalize
from .relation_model import STATES

@lru_cache(None)
def vocab(d):
    # All constants, unary rules and all genuinely binary truth tables.
    # No evaluator operators or domain identities are supplied.
    bank=[]
    for i in range(d):
        bank.extend([(i,i,0b1100),(i,i,0b0011)])
    for i,j in combinations(range(d),2):
        for v in range(16):
            if v not in (0,15,12,3,10,5):bank.append((i,j,v))
    return np.array(bank).T

def binary(x):
    i,j,rule=vocab(x.shape[-1])
    return ((rule>>(2*x[...,i]+x[...,j]))&1).astype(np.int8)

def packed(a):
    assert len(a)<=64
    return (np.asarray(a,np.uint64).T@(np.uint64(1)<<np.arange(len(a),dtype=np.uint64)))
def partitions(x,q):
    blocks=[]
    for k in range(1,min(3,x.shape[1])+1):
        ids=subsets(x.shape[1],k)
        bit=1<<np.arange(k)
        blocks.append((ids,(x[:,ids]@bit).T,(q[:,ids]@bit).T))
    return blocks

def distribution(x,z,q):
    n,d=x.shape
    h=z.shape[1]
    obs=np.column_stack([x>0,z>0]).astype(int)
    tests=np.asarray(q>0,int)
    y=(z>0).astype(int)
    families=partitions(obs[:,:d],tests)
    flags=np.concatenate([(p[:,:,None]==np.arange(2**ids.shape[1])).transpose(0,2,1).reshape(-1,n)
                         for ids,p,t in families])
    cell=packed(flags.T)
    signed=np.column_stack([obs[:,:d],1-obs[:,:d],np.ones(n),np.zeros(n)])
    replacement=packed(signed)
    rules=packed(binary(obs))
    target=packed(y)
    i,j,gate=vocab(d+h)
    prior=np.where(i==j,6.,1.)
    # Use a small error model. Attenuate evidence when no compact law is consistent.
    temp=np.exp(-5.*np.arange(n+1))
    table=[]
    costs=[]
    original=[]
    base_error=[]
    for col in range(h):
        err=rules^target[col]
        count=np.bitwise_count(err).astype(float)
        allowed=(i!=d+col)&(j!=d+col)
        order=np.argsort(np.where(allowed,count-.12*np.log(prior),np.inf))[:64]
        mass=prior[order]
        mass/=prior[allowed].sum()
        original.append((order,mass))
        outside=np.bitwise_count(err[order][None,:]&~cell[:,None])
        support=temp[outside]@mass
        base=float(mass@temp[count[order].astype(int)])
        base_error.append(count[order[0]])
        alt=np.bitwise_count((target[col]^replacement)[None,:]&cell[:,None])
        costs.append((support,alt))
        table.append(support[:,None]*temp[alt])
    # Infer a common context representation, without enforcing a one-to-one
    # mapping of outputs to exceptional cells. Include the no-exception model.
    matrix=np.stack(table,axis=1)
    base=np.array([mass@temp[np.bitwise_count(rules[o]^target[k])]for k,(o,mass)in enumerate(original)])
    cursor=0
    quality=[]
    for ids,p,t in families:
        size=1<<ids.shape[1]
        chunk=matrix[cursor:cursor+len(ids)*size].reshape(len(ids),size,h,-1)
        evidence=.6*chunk.mean(1)+.4*base[None,:,None]
        quality.append(np.log(evidence+1e-80).sum(1)-np.log(len(ids)*len(replacement)))
        cursor+=len(ids)*size
    logits=np.concatenate(quality)
    best=int(logits.argmax())
    group,source=np.unravel_index(best,logits.shape)
    delta=float(logits.max()-np.log(base+1e-80).sum())
    cursor=0
    for ids,p,t in families:
        size=1<<ids.shape[1]
        if group<len(ids):
            selected=slice(cursor+group*size,cursor+(group+1)*size)
            gates=t[group]
            break
        cursor+=len(ids)*size
        group-=len(ids)
    query_value=np.column_stack([tests,1-tests,np.ones(len(q)),np.zeros(len(q))])[:,source]
    # Convert each relation to a factor over possible states. Marginalize
    # over alternative binary rules and placements of exceptional cells.
    v=np.concatenate([np.broadcast_to(tests[:,None],(len(q),len(STATES),d)),
                      np.broadcast_to(STATES[None]>0,(len(q),len(STATES),h))],-1).astype(np.int8)
    energy=np.zeros(v.shape[:2])
    plain=np.zeros_like(energy)
    coverage=[]
    for k,(order,mass) in enumerate(original):
        err=rules[order]^target[k]
        outside=temp[np.bitwise_count(err[None]&~cell[selected,None])]
        alt=temp[costs[k][1][selected,source]]
        wt=outside*alt[:,None]*mass*.6/size
        raw=mass*temp[np.bitwise_count(err)]
        denom=.4*raw.sum()+wt.sum()
        # The queried cell can itself activate the exceptional relation.
        other=.4*raw[None,:]+wt.sum(0)[None,:]-wt[gates]
        key=2*v[:,:,i[order]]+v[:,:,j[order]]
        active=((gate[order].astype(np.int16)>>key)&1).astype(np.float32)
        compatible=active==(STATES[:,k]>0)[None,:,None]
        fallback=(query_value[:,None]==(STATES[:,k]>0)[None])
        val=((compatible*other[:,None]).sum(2)+fallback*wt[gates].sum(1)[:,None])/denom
        basic=(compatible*raw).sum(2)/raw.sum()
        energy+=np.log(.006+.988*val.clip(0,1))
        plain+=np.log(.03+.94*basic)
        coverage.append(float(wt.sum()/denom))
    return energy,plain,np.array([delta/h,np.mean(base_error)/n,np.mean(coverage),
                                      float(normalize(logits.ravel(),0).max())])
