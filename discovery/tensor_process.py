"""Amortized hidden-state induction. No local optimizer, simulator, rule bank or program execution."""
import torch
from torch import nn
import torch.nn.functional as F

class TensorProcess(nn.Module):
    """Attention between anonymous features of the same observations. Shared for both directions."""
    def __init__(self):
        super().__init__()
        self.weight=nn.Sequential(nn.Linear(6,24),nn.SiLU(),nn.Linear(24,16),nn.SiLU(),nn.Linear(16,3))
        self.output=nn.Sequential(nn.Linear(15,24),nn.SiLU(),nn.Linear(24,1))
    @staticmethod
    def lift(x):
        # Dense third tensor power with a constant channel, stored once per symmetric entry.
        # The compressed layout omits repeated powers of binary coordinates.
        d=x.size(-1)
        ij=torch.triu_indices(d,d,1,device=x.device)
        i,j=ij
        pair=x[:,:,i]*x[:,:,j]
        a,k=torch.where(j[:,None]<torch.arange(d,device=x.device))
        return torch.cat([x,pair,pair[:,:,a]*x[:,:,k]],-1)

    def bind(self,x,y):
        v=self.lift(x)
        n=x.size(1)
        cross=v.transpose(1,2)@y/n
        mean=v.mean(1)[:,:,None]
        bias=y.mean(1,keepdim=True)
        cov=cross-mean*bias
        data=torch.stack([cross.abs(),cov.abs(),mean.abs().expand_as(cross),bias.abs().expand_as(cross),
                  cross.abs().amax(1,keepdim=True).expand_as(cross),torch.full_like(cross,n**.5/8)],-1)
        weights=self.weight(data).softmax(1)
        moments=torch.cat([weights*cross[...,None],weights*cov[...,None]],-1)
        stats=torch.cat([weights.square().sum(1),weights.amax(1),(weights*cross.abs()[...,None]).sum(1)],-1)
        return moments,stats
    def read(self,ctx,q):
        moments,stats=ctx
        v=(self.lift(q)@moments.flatten(2)).view(len(q),q.size(1),stats.size(1),6)
        return self.output(torch.cat([v,stats[:,None].expand(-1,q.size(1),-1,-1)],-1)).squeeze(-1)
    def forward(self,x,y,q):
        return self.read(self.bind(x,y),q)

    @torch.no_grad()
    def compile(self,short,long):
        x,a,y=short
        u,b,v=long
        if not (a.size(2)>=2 and b.size(2)==a.size(2)+1 and torch.all(a==a[:,:1]) and torch.all(b[:,:,1:]==a[:,:1])):
            raise ValueError("need a common tail")
        latent=self(y,x,v)
        inferred=torch.where(latent>0,1.,-1.)
        return self.bind(torch.cat([u,b[:,:,0]],2),inferred)
    @torch.no_grad()
    def forecast(self,ctx,x,a):
        for event in a.unbind(2):
            x=torch.where(self.read(ctx,torch.cat([x,event],2))>0,1.,-1.)
        return x
