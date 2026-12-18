"""A neural recurrent inverse for task-specific codes. No solution enumeration or simulator calls."""
import torch
from torch import nn
import torch.nn.functional as F
from .latent_coordinates import discover

class Reader(nn.Module):
    """Learn a shared readout that resolves the most strongly measured channels first."""
    def __init__(self):
        super().__init__()
        self.decoder=nn.Sequential(nn.Linear(13,40),nn.SiLU(),nn.Linear(40,24),nn.SiLU(),nn.Linear(24,1))
    @staticmethod
    def layout(code,y):
        cov=y.mT@y/y.size(1)
        same=cov*(cov.abs()>.99999)
        count=same.abs().sum(2)
        p=code.project
        axis=same@p
        # Identical and inverted observations use a common coordinate.
        norm=axis.norm(dim=2)
        ray=axis/norm.clamp_min(1.e-6)[:,:,None]
        coupling=ray@axis.mT
        other=(same==0)
        # Acyclic, tied channels are decoded in parallel. No dependence on axis order.
        earlier=(norm[:,None,:]>norm[:,:,None]+1.e-5)&other
        preceding=coupling*earlier/count[:,None]
        pending=coupling*other*(~earlier)
        mass=(pending.abs()/count[:,None]).sum(2)
        energy=(pending.square()/count[:,None]).sum(2).sqrt()
        return ray,norm,preceding,pending/count[:,None],mass,energy
    @staticmethod
    def features(layout,value,base,decoded):
        ray,norm,preceding,pending,mass,energy=layout
        width=norm[:,None].clamp_min(1.e-5)
        projection=value@ray.mT
        residual=projection-decoded@preceding.mT
        estimate=residual-base.tanh()@pending.mT
        def broad(v):return v[:,None].expand_as(base)
        gain=residual/width
        adjusted=estimate/width
        return torch.stack([base*.25,torch.tanh(gain),torch.tanh(5*gain),
            torch.tanh(40*gain),torch.tanh(adjusted),gain.abs().clamp(max=3),
            adjusted.abs().clamp(max=3),broad(norm),broad(mass),broad(energy),
            broad(energy/(norm+energy+.0001)),broad((norm>1.e-5).float()),
            broad(preceding.abs().sum(2))],-1)
    def forward(self,code,y,base,teacher=None):
        layout=self.layout(code,y)
        p=torch.zeros_like(base)if teacher is None else teacher
        for _ in range(y.size(2) if teacher is None else 1):
            f=self.features(layout,code.values,base,p)
            out=self.decoder(f).squeeze(-1)
            p=torch.where(out>0,1.,-1.)
        return out

@torch.no_grad()
def consistency(code,logits):
    v=torch.where(logits>0,1.,-1.)
    return (v@code.project-code.values).abs().amax(2)<1.e-4
