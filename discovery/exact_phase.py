"""Integer accumulation for a learned periodic neural layer. No simulator or state table."""
import math
from .spectral_encoding import Moments,torch

class PhaseCode:
    def __init__(self,layer):
        self.dim=layer.readout.size(2)
        self.period=2*layer.orders.numel()
        scaled=layer.phase*(self.period/(2*math.pi))
        self.w=scaled.round().long()
        self.residual=(scaled-self.w).abs().amax((1,2))
        # Recompute the same moment decoder for the quantized network.
        m=Moments(len(self.w),self.dim,self.w.size(1)-1-self.dim,
                  self.w.size(2),layer.orders.numel())
        m.phase.copy_(self.w*(torch.tensor(2*math.pi/self.period,dtype=torch.float64)))
        self.decoder=m.decode().readout
        self.orders=layer.orders.long()

    def encode(self,x):
        return (x.long()@self.w[:,:self.dim])%self.period

    def advance(self,code,events):
        # Reduce before multiplication so the accumulator is bounded between batches.
        a=events.long().sum(2)%self.period
        length=torch.full_like(a[:,:,:1],events.size(2)%self.period)
        delta=torch.cat([a,length],2)@self.w[:,self.dim:]
        return (code+delta)%self.period

    def decode(self,code):
        ticks=code[:,:,:,None]*self.orders%self.period
        v=(ticks.double()*(2*math.pi/self.period)).sin().flatten(2)
        return v@self.decoder

    @torch.no_grad()
    def forecast(self,x,a):
        return torch.where(self.decode(self.advance(self.encode(x),a))>0,1.,-1.)
