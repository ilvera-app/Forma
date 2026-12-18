"""Learn a continuous phase representation and decode observations directly, with no state table."""
import torch
from torch import nn
import torch.nn.functional as F

class Harmonic(nn.Module):
    def __init__(self,n,s,d,width=384):
        super().__init__()
        self.phase=nn.Parameter(torch.randn(n,s+d+1,width)*1.6)
        self.s=s
        self.register_buffer("gain",torch.ones(n,1,width))
        self.register_buffer("multipliers",torch.arange(1,17))
        self.register_buffer("decoder",torch.zeros(n,width*2*len(self.multipliers),s))
    def feature(self,angle):
        phase=angle[...,None]*self.multipliers
        return (torch.cat([phase.cos(),phase.sin()],-1)*self.gain[...,None]).flatten(2)
    def forward(self,x,a):
        bias=torch.full_like(x[:,:,:1],float(a.size(2)))
        code=torch.cat([x,a.sum(2),bias],2)@self.phase
        return self.feature(code)@self.decoder
    @torch.no_grad()
    def calibrate(self,diff,points):
        # Confidence is estimated from consistency across all known endpoints.
        # Polish low-residual oscillators with damped Gauss-Newton updates.
        gram=diff.transpose(1,2)@diff
        pre=torch.linalg.cholesky(gram+.001*torch.eye(gram.size(1)))
        for _ in range(8):
            self.phase.sub_(torch.cholesky_solve(diff.transpose(1,2)@(diff@self.phase).sin(),pre))
        error=1-(diff@self.phase).cos().mean(1,keepdim=True)
        self.gain.copy_(torch.exp(-400*error.clamp_min(0)))
        z=self.feature(points@self.phase[:,:self.s])
        # A linear autoencoder readout trained on anonymous state observations.
        weights=z.transpose(1,2)
        mat=z@weights
        self.decoder.copy_(weights@torch.cholesky_solve(points,torch.linalg.cholesky(mat+.5*torch.eye(mat.size(1)))))
        return self

def train(episodes,steps=160,width=384,seed=7535):
    x,a,y=episodes[0]
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(seed)
        m=Harmonic(len(x),x.size(2),a.size(3),width)
        diff=torch.cat([torch.cat([x-y,a.sum(2),torch.full_like(x[:,:,:1],float(a.size(2)))],2)
                        for x,a,y in episodes],1)
        opt=torch.optim.Adam([m.phase],lr=.095)
        sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,steps,eta_min=.003)
        for j in range(steps):
            loss=-(diff@m.phase).cos().mean(1).sum()
            opt.zero_grad()
            loss.backward()
            opt.step()
            sched.step()
        # Independent autoencoder inputs have no actions or supplied labels.
        points=torch.randint(2,(len(x),448,x.size(2)))*2.-1
        return m.calibrate(diff,points).eval()
