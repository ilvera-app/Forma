"""Learn to remove a common end segment from paired duration distributions."""
import torch
from torch import nn
import torch.nn.functional as F
from .terminal import Dense

class Signal(nn.Module):
    def __init__(self,n,d,s):
        super().__init__()
        self.register_buffer("pairs",torch.triu_indices(d,d,1))
        self.base=Dense(n,d,d*8)
        self.head=Dense(n,d*8,s,.2)
        self.mixing=Dense(n,d+d*(d-1)//2,s,.3)
        self.a=Dense(n,d,32,.65)
        self.b=Dense(n,d,32,.65)
        self.c=Dense(n,d,32,.65)
        self.read=Dense(n,32,s,.2)
    def forward(self,u):
        i,j=self.pairs
        v=torch.cat([u,u.index_select(2,i)*u.index_select(2,j)],2)
        return self.mixing(v)+self.head(F.silu(self.base(u)))+self.read(self.a(u)*self.b(u)*self.c(u))

class Bridge(nn.Module):
    def __init__(self,n,s,d):
        super().__init__()
        self.undo=Signal(n,s,s)
        self.move=Signal(n,s+d,s)
    def forward(self,x,a):
        for event in a.unbind(2):
            x=torch.where(self.move(torch.cat([x,event],2))>0,1.,-1.)
        return x

def fit_layer(layer,x,y,steps,seed):
    opt=torch.optim.AdamW(layer.parameters(),lr=.025)
    rng=torch.Generator().manual_seed(seed)
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,steps,eta_min=.002)
    for _ in range(steps):
        ids=torch.randint(x.size(1),(96,),generator=rng)
        pred=layer(x[:,ids])
        loss=F.softplus(-pred*y[:,ids]).mean((1,2)).sum()
        opt.zero_grad()
        loss.backward()
        opt.step()
        sched.step()

def fit_bridge(short,long,steps=280,seed=931):
    x,a,y=short
    u,e,v=long
    if not (a.size(2)>=2 and e.size(2)==a.size(2)+1 and torch.all(a==a[:,:1]) and torch.all(e[:,:,1:]==a[:,:1])):
        raise ValueError("A common suffix is required")
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(seed)
        m=Bridge(len(x),x.size(-1),a.size(-1))
        # Both endpoints of the short run are observed. Fit the reverse direction.
        fit_layer(m.undo,y,x,steps,seed)
        with torch.no_grad():
            latent=m.undo(v)
            decoded=torch.where(latent>0,1.,-1.)
        # The latent target is produced by the network itself, never the simulator.
        fit_layer(m.move,torch.cat([u,e[:,:,0]],2),decoded,steps,seed+1)
        return m.eval()
