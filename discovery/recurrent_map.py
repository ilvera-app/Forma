"""Learn to revise uncertain state components by messages across observed effects."""
import torch
from torch import nn
import numpy as np
from .relation_model import load,load_joint,features
from .concept_policy import form,read_logits
from .order_search import discover

def links(x,y,q):
    # Consider relations between every pair of effect channels conditional on
    # every observed input, integrating over the identity of the conditioning bit.
    n,d=x.shape
    h=y.shape[1]
    sel=(x.T+1)/2
    mask=np.vstack([sel,1-sel,np.ones((1,n))])
    cross=np.einsum("ni,nj->nij",y,y)
    pair=(mask@cross.reshape(n,-1)).reshape(-1,h,h)
    count=mask.sum(-1)[:,None,None]
    avg=mask@y
    centered=pair-avg[:,:,None]*avg[:,None]/np.maximum(count,1)
    strength=np.abs(centered)/np.sqrt(count+1)
    choose=np.column_stack([q>0,q<0,np.ones(len(q))])
    score=(2.8*strength)[None]+(choose[:,:,None,None]-1)*100
    weight=np.exp(score-score.max(1,keepdims=True))
    weight/=weight.sum(1,keepdims=True)
    cov=(weight*centered[None]/(count[None]+1)).sum(1)
    corr=(weight*pair[None]/(count[None]+1)).sum(1)
    marginal=np.broadcast_to(pair[-1]/n,cov.shape)
    # Agreement of nearby inputs and their observed states.
    w=np.exp((q@x.T-d)*.44)
    w/=w.sum(1,keepdims=True)
    near=(w@cross.reshape(n,-1)).reshape(-1,h,h)
    values=np.stack([marginal,cov,corr,near],-1)
    values[:,np.arange(h),np.arange(h)]=0
    return values

class Extractor:
    def __init__(self):
        self.base=load_joint()
        self.head=load(16)

    @torch.no_grad()
    def build(self,x,y,q):
        a,b,c=[torch.tensor(v,dtype=torch.float32)for v in [x,y,q]]
        scores=read_logits(self.base,form(self.base,a,b),c).numpy()
        rows=[]
        for i,(obs,targets,test)in enumerate(zip(x,y,q)):
            obs,targets,test=[v.astype(float)for v in (obs,targets,test)]
            f=features(obs,targets,test,np.tanh(scores[i]/2))
            ref=self.head(torch.tensor(f,dtype=torch.float32)).numpy()
            forecast,support=discover(obs,targets,test)
            edge=links(obs,targets,test)
            sim=(test@obs.T)/obs.shape[1]
            w=np.exp(7*sim)
            w/=w.sum(1,keepdims=True)
            fixed=lambda v:np.broadcast_to(v,ref.shape)
            fields=np.stack([ref,scores[i],forecast,fixed(support[:,None]),w@targets,
                        fixed(sim.max(1)[:,None]),fixed(np.mean(abs(ref),1,keepdims=True))],-1)
            rows.append((np.concatenate([fields,f],-1),edge))
        return [torch.tensor(np.stack(v),dtype=torch.float32)for v in zip(*rows)]

class Dynamics(nn.Module):
    """Reuse the same cell at each inference step. No task or domain switch."""
    def __init__(self):
        super().__init__()
        self.encode=nn.Sequential(nn.Linear(22,32),nn.SiLU(),nn.Linear(32,16))
        self.cell=nn.GRUCell(16+12,16)
        self.read=nn.Sequential(nn.Linear(16,16),nn.SiLU(),nn.Linear(16,3))
        nn.init.zeros_(self.read[-1].weight)
        nn.init.zeros_(self.read[-1].bias)

    def forward(self,f,links,steps=3):
        base=f[...,0]
        origin=self.encode(f)
        memory=origin
        scores=base
        outputs=[]
        for _ in range(steps):
            y=torch.tanh(scores/2)
            v=links*y[...,None,:,None]
            msg=torch.cat([v.mean(-2),v.amin(-2),v.amax(-2)],-1)
            memory=self.cell(torch.cat([origin,msg],-1).flatten(0,-2),
                             memory.flatten(0,-2)).reshape_as(memory)
            a,b,c=self.read(memory).unbind(-1)
            scores=base*(1+torch.tanh(a))+b+f[...,2]*c
            outputs.append(scores)
        return torch.stack(outputs)
