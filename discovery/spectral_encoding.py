"""Learn hidden additive factors and decode with exact moments, without a lookup table."""
from .harmonic_memory import torch,nn

class Moments(nn.Module):
    def __init__(self,n,s,d,width,order=64):
        super().__init__()
        self.register_buffer("phase",torch.zeros(n,s+d+1,width,dtype=torch.float64))
        self.register_buffer("orders",torch.arange(1,order+1,dtype=torch.float64))
        self.register_buffer("readout",torch.zeros(n,width*order,s,dtype=torch.float64))
    def forward(self,x,a):
        v=torch.cat([x,a.sum(2),torch.full_like(x[:,:,:1],float(a.size(2)))],2).double()
        z=(v@self.phase)[...,None]*self.orders
        return (z.sin().flatten(2)@self.readout).float()

    @torch.no_grad()
    def decode(self):
        # Linear target cross-moment E[X_j sin(w.X)] on the independent signed cube.
        # Avoid divisions near zero by excluding the target factor from each product.
        s=self.readout.size(2)
        w=(self.phase[:,:s,:,None]*self.orders).flatten(2)
        coeff=w.sin()
        cos=w.cos()
        for i in range(s):
            prod=cos.clone()
            prod[:,i]=1.
            coeff[:,i]*=prod.prod(1)
        self.readout.copy_(coeff.transpose(1,2))
        return self

def fit(data,width=512,steps=128,seed=63489):
    x,a,y=data[0]
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(seed)
        diff=torch.cat([torch.cat([u-v,e.sum(2),torch.full_like(u[:,:,:1],float(e.size(2)))],2)for u,e,v in data],1)
        phase=nn.Parameter(torch.randn(len(x),diff.size(2),width)*1.6)
        opt=torch.optim.Adam([phase],lr=.095)
        sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,steps,eta_min=.003)
        for _ in range(steps):
            error=-(diff@phase).cos().mean(1).sum()
            opt.zero_grad()
            error.backward()
            opt.step()
            sched.step()
        with torch.no_grad():
            p=phase.double()
            u=diff.double()
            gram=u.transpose(1,2)@u
            root=torch.linalg.cholesky(gram+1e-6*torch.eye(gram.size(1)))
            for _ in range(10):
                p-=torch.cholesky_solve(u.transpose(1,2)@(u@p).sin(),root)
            # Prune phase units inconsistent with any known final outcome.
            keep=(1-(u@p).cos()).amax(1)<1e-10
            count=keep.sum(1)
            m=Moments(len(x),x.size(-1),a.size(-1),max(int(count.max()),1))
            for i,num in enumerate(count):
                m.phase[i,:,:num]=p[i,:,keep[i]]
            return m.decode().eval()
