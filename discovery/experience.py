"""A learned optimizer shared by different binary processes. Local state is ephemeral."""
import torch
from torch import nn
import torch.nn.functional as F
import functools

@functools.lru_cache(maxsize=64)
def indices(d):
    return torch.triu_indices(d,d,1)

def features(u):
    i,j=indices(u.size(2))
    return torch.cat([torch.ones_like(u[:,:,:1]),u,u.index_select(2,i)*u.index_select(2,j)],2)

def evolve(w,start,events):
    z=start
    for a in events.unbind(2):
        t=features(torch.cat([z,a],2))@w
        z=t.tanh()
    return t

def endpoint_error(w,episodes):
    # First-order meta-gradient. No supervision on any latent update.
    with torch.enable_grad():
        copy=w.detach().requires_grad_()
        loss=0.
        for x,a,y in episodes:
            v=evolve(copy,x,a)
            loss=loss+F.softplus(-v*y*2).sum()/len(episodes)/a.size(1)
        return -torch.autograd.grad(loss,copy)[0]

class Experience(nn.Module):
    def __init__(self):
        super().__init__()
        self.update=nn.Sequential(nn.Linear(15,18),nn.SiLU(),nn.Linear(18,12),nn.SiLU(),nn.Linear(12,2))
        self.init=nn.Parameter(torch.tensor(.48))
    def adapt(self,episodes,steps=8,prior=None):
        b,_,s=episodes[0][0].shape
        d=s+episodes[0][1].size(3)
        count=sum(t[0].size(1)for t in episodes)
        f=1+d*(d+1)//2
        eye=F.pad(torch.eye(s),(0,0,1,f-s-1)).expand(b,-1,-1)
        w=eye*self.init if prior is None else prior
        power=(torch.arange(f)>d).float()[None,:,None].expand_as(w)
        event=((torch.arange(f)>s)&(torch.arange(f)<=d)).float()[None,:,None].expand_as(w)
        old=torch.zeros_like(w)
        rms=torch.zeros_like(w)
        scale=(float(count)**.5)
        for k in range(steps):
            g=endpoint_error(w,episodes)/scale
            rms=.7*rms+.3*g.square()
            r=g/(rms+.01).sqrt()
            # Preserve polarity symmetry. Learn the amount of update and how much to forget.
            ctx=lambda u:u.expand_as(w)
            data=torch.stack([r.abs(),w.abs(),w*r,old*r,torch.log1p(g.abs()),torch.log1p(rms),
                  ctx(g.abs().amax(1,keepdim=True).log1p()),ctx(w.abs().sum(1,keepdim=True).log1p()),
                  ctx(w.abs().amax(1,keepdim=True)),eye,power,event,torch.full_like(w,k/steps),
                  torch.full_like(w,scale/8),torch.full_like(w,episodes[0][1].shape[2]/4)],-1)
            move,retention=self.update(data).unbind(3)
            w=w*torch.sigmoid(retention+2)+.32*torch.sigmoid(move-1.6)*r
            old=r
        return w

def practice(batch,mode):
    # Independent random sparse recurrent networks. No benchmark or task definitions.
    s,h=(6,4)if mode else (8,12)
    d=s+h
    signs=lambda *shape:torch.randint(2,shape)*2.-1
    def select():
        return F.one_hot(torch.randint(d,(batch,s)),d).transpose(1,2).float()*signs(batch,1,s)
    a,b,c=select(),select(),select()
    switch=torch.rand(batch,1,s)
    a=torch.where(torch.rand(batch,1,s)<.23,F.pad(torch.eye(s),(0,0,0,h))[None],a)
    proj=torch.randn(batch,d,s)*(torch.rand(batch,d,s)<.2)
    if not mode:
        a[:,:s]=0
        a[:,s:]=F.one_hot(torch.randint(h,(batch,s)),h).transpose(1,2).float()
        b[:,:s]=0
        b[:,s:]=F.one_hot(torch.randint(h,(batch,s)),h).transpose(1,2).float()
    def episode(n,l):
        x=signs(batch,n,s)if mode else torch.zeros(batch,n,s)
        events=signs(batch,n,l,h)
        z=x
        for e in events.unbind(2):
            u=torch.cat([z,e],2)
            p,q,r=u@a,u@b,u@c
            y=torch.where(switch<.3,p,torch.where(switch<.45,p*q,torch.where(switch<.7,
                (p+q+r*.7).sign(),torch.where(switch<.9,torch.where(r>0,q,p),(u@proj).sign()))))
            z=torch.where(y>0,1.,-1.)
        return x,events,z
    if mode:
        return [episode(16,3),episode(16,4)],episode(24,5)
    return [episode(32,1)],episode(24,1)
