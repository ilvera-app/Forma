"""Learn a joint distribution on entire effects, including inverse and residual evidence."""
from .relation_model import STATES,features,local,feasible,load,load_joint
from .concept_policy import form,read_logits
import torch,numpy as np
from torch import nn
import torch.nn.functional as F

def logprob(logits,out):
    return (
        .5*logits@out.T-np.logaddexp(logits/2,-logits/2).sum(1,keepdims=True))

def joint_features(x,z,q,ref,mask,reverse):
    prior=z.mean(0)
    # Estimate interactions left after projecting the response onto inputs.
    xc=x-x.mean(0)
    c=np.cov(z.T)
    beta=np.linalg.solve(xc.T@xc+6*np.eye(x.shape[1]),xc.T@z)
    residual=np.cov((z-xc@beta).T)
    energies=[]
    for cov in [c,residual]:
        inv=np.linalg.inv(cov+.32*np.eye(len(cov)))
        np.fill_diagonal(inv,0)
        diff=STATES[None]-np.tanh(ref[:,None]/2)
        energies.append(-.5*((diff@inv)*diff).sum(-1))
    # Reverse likelihood vs independent Bernoulli prior, normalized per query.
    backward=logprob(reverse,q).T
    backward-=backward.max(1,keepdims=True)
    near=np.max(z@STATES.T,axis=0)
    states=STATES-prior
    fields=[np.broadcast_to(states@prior,mask.shape),np.broadcast_to(near/4,mask.shape),
            *energies,np.clip(backward,-12,0)/4]
    return np.stack(fields,-1)

class Evidence:
    def __init__(self):
        self.base=load_joint()
        self.head=load(16)
    @torch.no_grad()
    def build(self,data):
        inputs=[torch.tensor(a,dtype=torch.float32)for a in data]
        x,z,r,q=inputs
        grid=torch.tensor(STATES,dtype=torch.float32).repeat(len(x),1,1)
        effects,pipe,direct,combo,_=self.base.predict(*inputs)
        neural=read_logits(self.base,form(self.base,z,r),grid).sigmoid().numpy()
        rev=read_logits(self.base,form(self.base,z,x),grid).numpy()
        bonus=torch.stack([a.sigmoid().prod(2)for a in [pipe,direct,combo]],2).numpy()
        rows=[]
        for i,(a,b,c,u)in enumerate(zip(*data)):
            f=features(a,b,u,np.tanh(effects[i].numpy()/2))
            sparse=(local(b,c,STATES)[0]+1)/2
            goals=(.75*sparse+.25*neural[i]).prod(1)
            mask=feasible(a,b,u)
            ref=self.head(torch.tensor(f,dtype=torch.float32)).numpy()
            joint=joint_features(a,b,u,ref,mask,rev[i])
            rows.append((f,effects[i].numpy(),ref,mask,joint,goals,bonus[i]))
        return tuple(torch.tensor(np.stack(v),dtype=torch.float32) for v in zip(*rows))

class Consequences(nn.Module):
    def __init__(self):
        super().__init__()
        self.register_buffer("states",torch.tensor(STATES,dtype=torch.float32))
        self.mix=nn.Sequential(nn.Linear(18,36),nn.SiLU(),nn.Linear(36,16),nn.SiLU(),nn.Linear(16,3))
        self.calibration=nn.Sequential(nn.Linear(6,16),nn.SiLU(),nn.Linear(16,5))
        self.action=nn.Sequential(nn.Linear(8,24),nn.SiLU(),nn.Linear(24,12),nn.SiLU(),nn.Linear(12,1))
        for layer in [self.mix,self.calibration,self.action]:
            nn.init.zeros_(layer[-1].weight)
            nn.init.zeros_(layer[-1].bias)
    def forward(self,f,base,ref,mask,e,goals,bonus):
        info=torch.stack([ref.abs().mean(-1),base.abs().mean(-1),(ref*base<0).float().mean(-1),
            f[...,12].mean(-1),mask.mean(-1),f[...,10].mean(-1)],-1)
        context=info.unsqueeze(-2).expand(-1,-1,8,-1)
        v=self.mix(torch.cat([f[...,:5],f[...,10:],context,ref.unsqueeze(-1),base.unsqueeze(-1)],-1))
        logits=ref*(1+v[...,0].tanh())+base*v[...,1].tanh()+v[...,2]
        adjust=self.calibration(info)
        score=.5*logits@self.states.T+(mask-1)*50
        score=score+(e*adjust[...,:5].unsqueeze(2)).sum(-1)
        prob=score.softmax(-1)
        good=(prob*goals[:,None]).sum(-1).clamp(1e-5,1-1e-5)
        stats=torch.cat([bonus,good.unsqueeze(-1),prob.amax(-1,keepdim=True),info[:,:,:3]],-1)
        rating=torch.logit(good)+self.action(stats).squeeze(-1)
        return rating,score,prob@self.states
