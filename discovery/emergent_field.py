"""Learn local polynomial coordinates from joint moments, shared across every task."""
import torch
from torch import nn
import torch.nn.functional as F

class Emergent(nn.Module):
    def __init__(self,width=4):
        super().__init__()
        self.width=width
        self.edge=nn.Sequential(nn.Linear(18,24),nn.SiLU(),nn.Linear(24,16),nn.SiLU(),nn.Linear(16,width*2))
        self.combine=nn.Sequential(nn.Linear(5*width+5,32),nn.SiLU(),nn.Linear(32,16),nn.SiLU(),nn.Linear(16,1))
    def encode(self,x,z):
        b,n,d=x.shape
        c=z.size(-1)
        data=torch.cat([x,z,torch.ones_like(z[:,:,:1])],2)
        i,j=torch.triu_indices(data.size(2),data.size(2),1)
        node=torch.arange(d,d+c)
        ok=(i[None]!=node[:,None])&(j[None]!=node[:,None])
        v=data[:,:,i]*data[:,:,j]
        centered=z-z.mean(1,keepdim=True)
        cross=centered.mT@v/n
        raw=z.mT@v/n
        edges=centered.mT@data/n
        obs=z.mT@data/n
        mi,mj=data.mean(1)[:,None,i],data.mean(1)[:,None,j]
        m0=z.mean(1)[:,:,None]
        mv=v.mean(1)[:,None]
        ci,cj=edges[:,:,i],edges[:,:,j]
        gram=v.mean(1)[:,None]-mi*mj
        triple=cross-mi*cj-mj*ci
        abs_pair=torch.maximum(ci.abs(),cj.abs())
        weak=torch.minimum(ci.abs(),cj.abs())
        def broadcast(a):return torch.broadcast_to(a,cross.shape)
        info=torch.stack([raw.abs(),cross.abs(),triple.abs(),broadcast(mv.abs()),broadcast(gram.abs()),
            broadcast(m0.abs()),abs_pair,weak,ci*cj*raw,ci*cj*broadcast(gram),
            (ci.abs()+cj.abs())*.5,(raw.abs()*ok).amax(2,keepdim=True).expand_as(raw),
            (abs_pair*ok).amax(2,keepdim=True).expand_as(raw),broadcast((i>=d).float()),
            broadcast((j>=d).float()),broadcast((j==d+c).float()),raw*m0*mv,
            torch.maximum(obs[:,:,i].abs(),obs[:,:,j].abs())],-1)
        key,value=self.edge(info).chunk(2,-1)
        w=key.masked_fill(~ok[:,:,None],-torch.inf).softmax(2)
        coefficient=w*(raw[...,None]+value*cross[...,None])
        static=torch.cat([w.amax(2),w.square().sum(2),(w*raw.abs()[...,None]).sum(2),m0],-1)
        return i,j,coefficient,w,static
    def read(self,ctx,q,base,steps=4):
        i,j,coef,w,static=ctx
        b,k,d=q.shape
        c=base.size(2)
        flat=lambda u:u.transpose(1,2).flatten(2)
        coef,w=map(flat,(coef,w))
        extra=static[:,None].expand(-1,k,-1,-1)
        value=base
        for t in range(steps):
            lifted=torch.cat([q,torch.tanh(value*.5),torch.ones_like(value[:,:,:1])],2)
            signal=lifted[:,:,i]*lifted[:,:,j]
            prediction=(signal@coef).reshape(b,k,c,self.width)
            certainty=(signal.abs()@w).reshape(b,k,c,self.width)
            previous=torch.stack([base*.25,torch.tanh(.5*base),torch.tanh(value*.5),torch.full_like(base,t/max(1,steps-1))],-1)
            value=self.combine(torch.cat([prediction,certainty,extra,previous],-1)).squeeze(-1)
        return value
    def forward(self,x,z,q,base):
        return self.read(self.encode(x,z),q,base)

def random_circuits(b,level,d=12,c=8,n=32,k=8):
    """Unknown sparse networks. Random wiring, nonlinearities, failures and relabelling."""
    sign=lambda *s:torch.randint(2,s)*2.-1
    x=sign(b,n+k,d)
    z=x[:,:,:c].clone()
    kinds=torch.rand(b,1)
    failure=torch.rand(b,1)*.19
    def pick(values):
        return values.gather(2,torch.randint(values.size(2),(b,1,1)).expand(-1,n+k,-1))[:,:,0]
    for j in range(c):
        prev=torch.cat([x,z[:,:,:j]],2)
        a=z[:,:,j] if level%3!=0 else pick(x)
        gate=pick(z[:,:,:j]) if j and level%3==2 else pick(prev)
        gate=gate*sign(b,1)
        act=torch.rand(b,1)
        thresh=(a+gate+sign(b,1)).sign()
        mix=torch.where(pick(x)>0,a,gate)
        out=torch.where(act<.24,a*gate,torch.where(act<.64,thresh,torch.where(act<.83,mix,a)))
        if level%3==1:out=out*sign(b,1)
        rnd=pick(prev)
        corrupt=torch.where(kinds<.4,sign(b,n+k),rnd)
        z[:,:,j]=torch.where(torch.rand(b,n+k)<failure,corrupt,out)
    def shuffle(v):
        return v.gather(2,torch.rand(b,v.size(-1)).argsort(1)[:,None].expand_as(v))
    x,z=shuffle(x),shuffle(z)
    return x[:,:n],z[:,:n],x[:,n:],z[:,n:]
