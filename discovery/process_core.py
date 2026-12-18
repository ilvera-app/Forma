"""A shared transition predictor trained through its own imagined states."""
import torch
from torch import nn
import numpy as np

class Process(nn.Module):
    def __init__(self):
        super().__init__()
        self.assign=nn.Sequential(nn.Linear(9,24),nn.SiLU(),nn.Linear(24,16),nn.SiLU(),nn.Linear(16,6))
        self.output=nn.Sequential(nn.Linear(25,36),nn.SiLU(),nn.Linear(36,20),nn.SiLU(),nn.Linear(20,1))

    def observe(self,x,y):
        n=x.shape[1]
        a=x.mean(1)
        b=y.mean(1)
        u=x-a[:,None]
        v=y-b[:,None]
        dep=v.transpose(1,2)@u/n
        pair=((v.transpose(1,2)[:,:,:,None]*u[:,None]).transpose(-2,-1)@u[:,None])/n
        links=(u.transpose(1,2)@u)/n
        def extend(t):return t.expand_as(dep)
        facts=torch.stack([dep,abs(dep),extend(a[:,None]),extend(b[:,:,None]),
            abs(pair).amax(-1),abs(pair).mean(-1),extend(abs(dep).amax(1,keepdim=True)),
            extend(abs(dep).amax(2,keepdim=True)),extend(abs(links).mean(-1)[:,None])],-1)
        p=self.assign(facts)
        alpha=p[...,:4].softmax(2)
        direct=p[...,4].softmax(-1)*p[...,5].tanh()
        return x,y,b,dep,alpha,direct

    def forward(self,context,q):
        x,y,b,dep,alpha,direct=context
        # Each observation and input channel is anonymous. Attention is learned
        # from the observed effect dependencies, including second moments.
        batch,t,d=q.shape
        ydim=y.shape[-1]
        query=q[:,:,None,:]*x[:,None]
        weights=alpha.permute(0,2,1,3).flatten(2)
        sim=(query.flatten(1,2)@weights).reshape(batch,t,len(x[0]),ydim,4)
        attend=(6*sim).softmax(2)
        signed=y[:,None,:,:,None]
        mean=(attend*signed).sum(2)
        peak=sim.amax(2)
        collision=attend.square().sum(2)
        # Compare the strongest evidence for opposite predictions.
        pos=(sim+2*signed).amax(2)-2
        neg=(sim-2*signed).amax(2)-2
        measures=torch.stack([b[:,None].expand(-1,t,-1),
            abs(dep).amax(2)[:,None].expand(-1,t,-1),
            q@dep.transpose(1,2),q@direct.transpose(1,2),
            (query.mean(-1)*5).softmax(-1)@y],-1)
        return self.output(torch.cat([mean,peak,collision,pos.clamp_min(-1),
                                      neg.clamp_min(-1),measures],-1)).squeeze(-1)
