"""A single learned density and utility, with replayable structural hypotheses."""
import numpy as np,torch
from torch import nn
from .relation_model import STATES,local,load_joint,form,read_logits,forecast,feasible,load
from .relation_bank import features
from .conditional_laws import distribution
from .latent_factors import word_law
from .recode import induce
from forma.paths import require

def evidence(x,z,q,ref,fit):
    # All proposals see only the visible rows. Their energies share the same state space.
    mask=feasible(x,z,q)
    base=.5*ref@STATES.T
    sparse=.5*(2*np.arctanh(np.clip(fit[:,:,1],-.998,.998)))@STATES.T
    gate,plain,info=distribution(x,z,q)
    law=word_law(x,z,q)
    code=induce(x,z,q)
    proof=[p[0]for p in (code,law)if p is not None]
    proposed=np.mean(proof,axis=0) if proof else np.zeros_like(ref)
    structure=proposed@STATES.T
    # Residual correlations after fitting observed input variation.
    centered=x-x.mean(0)
    beta=np.linalg.solve(centered.T@centered+4*np.eye(x.shape[1]),centered.T@z)
    covariance=np.cov((z-centered@beta).T)
    inverse=np.linalg.inv(covariance+.35*np.eye(z.shape[1]))
    np.fill_diagonal(inverse,0)
    dif=STATES[None]-np.tanh(ref[:,None]/2)
    corr=-.5*((dif@inverse)*dif).sum(-1)
    terms=np.stack([base,sparse,plain,gate,corr,structure],-1)
    terms-=terms.max(1,keepdims=True)
    stats=np.array([*np.clip(info,-10,10),
        float(code is not None),*(code[1:]if code else [0.,0.,0.]),float(law is not None),
        np.mean(abs(ref)),mask.mean(),np.abs(z.mean(0)).mean(),
        np.abs(x.T@z/len(x)).max(0).mean(),fit[0,:,10].mean(),fit[0,:,11].mean()])
    probs=np.exp(np.clip(terms,-60,0))
    props=probs/probs.sum(1,keepdims=True)
    # Agreement, certainty and contradictions, per query.
    uncertainty=props.max(1)
    agree=((props.transpose(0,2,1)@STATES)*np.tanh(ref[:,None,:]/2)).mean(2)
    support=(props*mask[:,:,None]).sum(1)
    meta=np.column_stack([np.tile(stats,(len(q),1)),uncertainty,agree,support])
    return terms,mask,meta

class Evidence:
    def __init__(self):
        self.base=load_joint()
        self.head=load(16)
    @torch.no_grad()
    def build(self,x,z,r,q):
        require(x.shape[-1]==q.shape[-1]==12 and z.shape[-1]==8 and r.shape[-1]==2,"shape")
        require(all(np.isin(v,[-1,1]).all()for v in [x,z,r,q]),"signed inputs")
        args=[torch.tensor(v,dtype=torch.float32)for v in (x,z,r,q)]
        logits,_,_,old,_=self.base.predict(*args)
        neural=read_logits(self.base,form(self.base,args[1],args[2]),
            torch.tensor(STATES,dtype=torch.float32).repeat(len(x),1,1)).sigmoid().numpy()
        results=[]
        for i,(a,h,v,u)in enumerate(zip(x,z,r,q)):
            a,h,v,u=[item.astype(float)for item in (a,h,v,u)]
            f=features(a,h,u,np.tanh(logits[i].numpy()/2))
            ref=self.head(torch.tensor(f,dtype=torch.float32)).numpy()
            t,m,c=evidence(a,h,u,ref,f)
            goals=(local(h,v,STATES)[0]+1)/2
            results.append((t,m,c,np.stack([goals,neural[i]],-1),old[i].sigmoid().prod(-1).numpy()))
        return tuple(torch.tensor(np.stack(v),dtype=torch.float32)for v in zip(*results))

class Inductive(nn.Module):
    def __init__(self):
        super().__init__()
        self.selector=nn.Sequential(nn.Linear(33,48),nn.SiLU(),nn.Linear(48,24),nn.SiLU(),nn.Linear(24,7))
        self.judge=nn.Sequential(nn.Linear(6,16),nn.SiLU(),nn.Linear(16,1))
        self.mix=nn.Sequential(nn.Linear(5,12),nn.SiLU(),nn.Linear(12,1))
        for net in [self.selector,self.judge,self.mix]:
            nn.init.zeros_(net[-1].weight)
            nn.init.zeros_(net[-1].bias)
        self.register_buffer("prior",torch.tensor([1.,.04,.04,.04,0.,.6,20.]))
    def forward(self,term,mask,ctx,goals,old):
        w=self.selector(ctx)
        factors=torch.cat([2*torch.sigmoid(w[...,:1]),1.8*torch.sigmoid(w[...,1:4]-3.8),
            torch.tanh(w[...,4:5]),5*torch.sigmoid(w[...,5:6]-2),
            40*torch.sigmoid(w[...,6:7])],-1)
        logits=(term*factors[:,:,:6].unsqueeze(2)).sum(-1)+(mask-1)*factors[:,:,6:7]
        sparse,neural=goals.unbind(-1)
        joined=torch.cat([sparse,neural,(sparse-neural).abs()],-1)
        # Calibrate joint success probability directly, without target effects at inference.
        utility=(.75*sparse+.25*neural).prod(-1).clamp(1e-6,1-1e-6)
        value=torch.sigmoid(torch.logit(utility)+self.judge(joined).squeeze(-1))
        posterior=logits.softmax(2)
        expected=(posterior*value[:,None]).sum(2).clamp(1e-6,1-1e-6)
        aux=torch.stack([expected,old,posterior.amax(2),mask.mean(2),factors[:,:,0]],-1)
        score=torch.logit(expected)+self.mix(aux).squeeze(-1)
        return score,logits,factors
