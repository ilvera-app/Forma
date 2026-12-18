"""Conditioned neural information transport. Receives only input/output demonstrations."""
import torch
from torch import nn
import torch.nn.functional as F

class Transport(nn.Module):
    def __init__(self):
        super().__init__()
        self.role=nn.Sequential(nn.Linear(6,24),nn.SiLU(),nn.Linear(24,7))
        self.quality=nn.Sequential(nn.Linear(9,24),nn.SiLU(),nn.Linear(24,6))
        self.first=nn.Sequential(nn.Linear(13,24),nn.SiLU(),nn.Linear(24,1))
        self.round=nn.Sequential(nn.Linear(15,24),nn.SiLU(),nn.Linear(24,1))
        self.out=nn.Sequential(nn.Linear(11,24),nn.SiLU(),nn.Linear(24,1))
    def forward(self,x,y,q):
        b,n,d=x.shape
        c=y.size(2)
        u=x-x.mean(1,keepdim=True)
        v=y-y.mean(1,keepdim=True)
        joint=torch.cat([u,v],-1)
        proj=torch.linalg.inv(torch.eye(d+c)+joint.transpose(1,2)@joint*32)
        links=proj[:,:d,d:]
        r=x.transpose(1,2)@y/n
        corr=x[:,:,:,None]*y[:,:,None,:]
        raw=corr.flatten(2)
        # One distributed message for every observation and possible channel link.
        cross=(u.transpose(1,2)@(raw-raw.mean(1,keepdim=True))/n).view(b,d,d,c)
        strength=links.abs().sum(2)
        stats=torch.stack([strength,links.sum(2),r.square().sum(2),r.sum(2),
                        strength.mean(1,keepdim=True).expand_as(strength),cross.square().sum((2,3))/d],-1)
        g=self.role(stats)
        gates=4*torch.sigmoid(g[:,:,:6]-2)
        include=g[:,:,6].sigmoid()
        z=torch.cat([x,q],1)
        sim=(z[:,None]*gates.transpose(1,2)[:,:,None])@x[:,None].transpose(-1,-2)
        mask=torch.eye(len(z[0]),n,dtype=torch.bool)
        sim=sim.masked_fill(mask,-1e3)
        w=sim.softmax(-1)
        # Estimate which types of variation each edge can carry.
        h=cross.abs()
        static=torch.stack([r,links,h.amax(1),h.square().sum(1),
            r.amax(1,keepdim=True).expand_as(r),r.amax(2,keepdim=True).expand_as(r),
            strength[:,:,None].expand_as(r),include[:,:,None].expand_as(r),r.abs()],-1)
        features=self.quality(static)
        def messages(vec):
            return (w@vec[:,None]).permute(0,2,3,1).reshape(b,len(z[0]),d,c,6)
        evidence=messages(raw)
        const=features[:,None].expand_as(evidence)
        bias=(w.square().sum(-1)).transpose(1,2).mean(-1)[:,:,None,None,None].expand(b,-1,d,c,1)
        score=self.first(torch.cat([evidence,const,bias],-1)).squeeze(-1)
        # Competing links exchange consistency messages. Only real demonstrations constrain edges.
        def couple(score):
            p=score.softmax(2)
            return (score-(p.sum(3,keepdim=True)+.06).log()).softmax(2)
        p=couple(score)
        active=p[:,:n]*(corr+1)*.5
        observed=active/(.01+active.sum(2,keepdim=True))
        signal=messages((observed-p[:,:n]).flatten(2))
        summary=torch.stack([score,p,(p.sum(3,keepdim=True)).expand_as(p)],-1)
        p=couple(score+self.round(torch.cat([signal,evidence,summary],-1)).squeeze(-1))[:,n:]
        guess=(p*q[:,:,:,None]).sum(2)
        known=(w[:,:,n:]@y[:,None]).permute(0,2,3,1)
        confidence=torch.stack([guess,p.amax(2),p.square().sum(2),q@links,q@r],-1)
        return self.out(torch.cat([confidence,known],-1)).squeeze(-1)

def practice(batch,cols=8,dim=12,n=32,k=5):
    """Random switching circuits. No problem names, goal formulas, or benchmark code."""
    x=torch.randint(2,(batch,n+k,dim))*2.-1
    r=torch.rand(batch,dim).argsort(1)
    u=x.gather(2,r[:,None].expand_as(x))
    z=u[:,:,:cols]
    def perm():return torch.rand(batch,cols).argsort(1)
    order=perm()
    kind=torch.rand(batch,1,1)
    p=torch.rand(batch,1,1)
    for j in range(dim-cols):
        swap=perm()
        partner=perm()
        # Independently sampled exchange networks and commuting translations.
        group=(torch.arange(cols)[None]^torch.randint(cols,(batch,1))).gather(1,order)
        idx=order.argsort(1).gather(1,group)
        route=torch.where(kind[:,0]<.45,idx,swap)
        dest=z.gather(2,route[:,None].expand_as(z))
        nearby=z.gather(2,partner[:,None].expand_as(z))
        op=torch.where(torch.rand(batch,1,1)<.5,torch.maximum(dest,nearby),torch.minimum(dest,nearby))
        dest=torch.where((kind>.8)&(torch.rand(batch,1,cols)<.22),op,dest)
        z=torch.where((u[:,:,[j+cols]]>0)&(torch.rand(batch,1,1)<(.6+.4*p)),dest,z)
    z=z.gather(2,perm()[:,None].expand_as(z))
    return x[:,:n],z[:,:n],x[:,n:],z[:,n:]
