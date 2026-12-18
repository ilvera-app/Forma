"""A conditional neural model of binary observations. No text, action IDs or task IDs."""
import math,torch
from torch import nn
import torch.nn.functional as F

class Message(nn.Module):
    def __init__(self,width):
        super().__init__()
        self.row=nn.Sequential(nn.Linear(2*width,width),nn.SiLU(),nn.Linear(width,width))
        self.col=nn.Sequential(nn.Linear(2*width,width),nn.SiLU(),nn.Linear(width,width))
        self.gate=nn.Linear(width,1)
    def forward(self,R,s,h):
        n,d=R.shape[1:]
        feedback=R.transpose(1,2).bmm(s)/math.sqrt(n)
        h=h+self.col(torch.cat([h,feedback],-1))
        weights=self.gate(h).softmax(1)
        signal=R.bmm(h*weights)
        s=s+self.row(torch.cat([s,signal],-1))
        return s,h

class World(nn.Module):
    def __init__(self,width=24,depth=3):
        super().__init__()
        self.row=nn.Sequential(nn.Linear(4,width),nn.SiLU(),nn.Linear(width,width))
        self.col=nn.Sequential(nn.Linear(5,width),nn.SiLU(),nn.Linear(width,width))
        self.rounds=nn.ModuleList(Message(width)for _ in range(depth))
        self.pool=nn.Linear(width,2)
        self.head=nn.Sequential(nn.Linear(width*3+2,width),nn.SiLU(),nn.Linear(width,1))
    def forward(self,x,y,q,inspect=False):
        # x [batch,observations,properties], y signed [batch,observations], q [batch,queries,properties]
        b,t,d=q.shape
        n=x.shape[1]
        r=(x[:,None,:,:]*q[:,:,None,:]).reshape(b*t,n,d)
        v=y[:,None,:].expand(-1,t,-1).reshape(b*t,n)
        bias=v.mean(1,keepdim=True)
        a=r.mean(1)
        c=r.transpose(1,2).bmm(v.unsqueeze(2)).squeeze(2)/n
        scale=math.sqrt(n)
        residual=c-a*bias
        margin=r.mean(2)
        s=self.row(torch.stack([v,margin,margin*v,bias.expand_as(v)],2))
        h=self.col(torch.stack([a,c,residual*scale,residual.abs()*scale,bias.expand_as(c)],2))
        for layer in self.rounds:s,h=layer(r,s,h)
        weights=self.pool(s).softmax(1)
        read=weights.transpose(1,2).bmm(s).flatten(1)
        summary=torch.cat([read,h.mean(1),bias,torch.full_like(bias,math.log(n)/4)],1)
        out=self.head(summary).view(b,t)
        if inspect:return out,h.view(b,t,d,-1),weights.view(b,t,n,-1)
        return out

def sample(b,n,d,rng):
    # Independent random computation graphs. The network never sees the graph.
    x=torch.randint(2,(b,n,d),generator=rng).float()*2-1
    gather=torch.rand(b,d,generator=rng).argsort(1)
    z=x.gather(2,gather[:,None].expand(-1,n,-1))
    z=z*(torch.randint(2,(b,1,d),generator=rng)*2-1)
    k=torch.randint(1,min(d,8)+1,(b,1,1),generator=rng)
    active=(torch.arange(d)<k).float()
    a,c,e,f=z[:,:,:4].unbind(2)
    draws=[a,torch.minimum(a,c),torch.maximum(a,c),a*c,torch.where(a>0,c,e),
           torch.maximum(torch.minimum(a,c),torch.minimum(e,f))]
    code=((z[:,:,:4]>0).long()*(2**torch.arange(4))).sum(-1)
    draws.append(torch.randint(2,(b,16),generator=rng).gather(1,code).float()*2-1)
    weights=torch.randn(b,1,d,generator=rng)*active
    w=(weights*z).sum(2)
    offset=torch.randn(b,1,generator=rng)*.7
    draws.extend([torch.sign(w+offset),torch.sign((active*z).sum(2)+offset),
                  torch.sign(w+torch.randn(b,1,generator=rng)*a*c+offset),
                  torch.sign(w+torch.randn(b,1,generator=rng)*c*e+torch.randn(b,1,generator=rng)*e*f+offset)])
    state=torch.randn(b,1,d,generator=rng)*active
    for _ in range(2):
        m=torch.randn(b,d,d,generator=rng)*active
        state=torch.tanh((z+state).bmm(m))
    draws.append(torch.sign(state[:,:,0]+offset*.2))
    families=torch.stack(draws,2)
    choice=torch.randint(len(draws),(b,1,1),generator=rng)
    y=families.gather(2,choice.expand(-1,n,-1)).squeeze(-1)
    y=y*(torch.randint(2,(b,1),generator=rng)*2-1)
    return x,y
