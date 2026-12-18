"""Neural-only decoding from a discovered code and a conditional nonlinear map."""
import torch
from torch import nn
import torch.nn.functional as F
from .latent_coordinates import discover
from .coordinate_policy import validate

class Reliability(nn.Module):
    """Estimate the chance of a correct entire outcome, trained on independent measurements."""
    def __init__(self):
        super().__init__()
        self.read=nn.Sequential(nn.Linear(32,40),nn.SiLU(),nn.Linear(40,24),nn.SiLU(),nn.Linear(24,2))
    def forward(self,h):return self.read(h)

class Implicit(nn.Module):
    def __init__(self,core,field,trust=None):
        super().__init__()
        self.core=core
        self.field=field
        self.trust=trust if trust is not None else Reliability()

    @torch.no_grad()
    def infer(self,x,z,q):
        e=self.core.prior.encoder
        base=e(x,z,q)
        code=discover(x,z,q)
        a=self.core.reader(code,z,base)
        b=self.field(x,z,q,base)
        # Both latent representations are estimated only from demonstrations.
        # No deterministic bit decoder is called, including for verification.
        def features(v):
            correction=(v.sign()@code.project-code.values).abs()
            certainty=v.abs()
            return torch.stack([certainty.mean(2),certainty.amin(2),certainty.amax(2),
                F.logsigmoid(certainty).sum(2),correction.mean(2),correction.amax(2),
                (base*v>0).float().mean(2),(v.sign()==base.sign()).float().mean((1,2))[:,None].expand_as(v[:,:,0])],-1)
        support_x,support_z=x[:,:24],z[:,:24]
        probe=e(support_x,support_z,x[:,24:])
        alt=self.field(support_x,support_z,x[:,24:],probe)
        def probe_stats(v):
            margin=v*z[:,24:]
            return torch.stack([F.softplus(-margin).mean((1,2)),(margin>0).all(2).float().mean(1),
                                (margin>0).float().mean((1,2))],1)
        diag=code.project.diagonal(dim1=1,dim2=2)
        stats=torch.stack([code.initial/8,code.stage1/8,code.rank/8,code.used/12,diag.amin(1),
                   diag.amax(1),diag.square().mean(1),z.mean(1).abs().mean(1)],1)
        static=torch.cat([stats,probe_stats(probe),probe_stats(alt)],1)[:,None].expand(-1,q.size(1),-1)
        extra=torch.stack([(a*b>0).float().mean(2),base.abs().mean(2)],-1)
        h=torch.cat([features(a),features(b),static,extra],-1)
        return a,b,h

    @torch.no_grad()
    def proposals(self,x,z,r,q,*,old=None):
        validate(x,z,r,q)
        if old is None:old=self.core.prior.decide(x,z,r,q)[0].argmax(1)
        a,b,h=self.infer(x,z,q)
        good=self.trust(h).sigmoid()
        use=(good[:,:,1]>good[:,:,0])
        v=torch.where(use[:,:,None],b,a)
        confidence=good.amax(2)
        signs=torch.where(v>0,1.,-1.)
        neural=self.core.judge.predict(z,r,signs)
        stable=self.core.prior.goals.predict(z,r,r,signs)
        both=torch.stack([neural,stable],-1)
        # Train and apply the same estimates to both the proposed and displaced choices.
        initial=self.core.guard(old,both,confidence>=.95,2.5,2.)
        expanded=self.core.guard(old,both,confidence>=.95,0.,0.)
        study=self.core.guard(old,both,confidence>=.75,.5,.5)
        score=F.logsigmoid(both).sum((2,3))
        loose=score.argmax(1)
        oldh=h[torch.arange(len(x)),old]
        newh=h[torch.arange(len(x)),expanded]
        # Fixed feature layout for monotone learning. Bit 6 signals a checked proposal.
        def describe(v):
            row=both[torch.arange(len(x)),v]
            return torch.cat([row.amin(1),row.amax(1),good[torch.arange(len(x)),v]],1)
        changing=(expanded!=initial)&(initial==old)
        features=torch.cat([describe(old),changing.float()[:,None],describe(expanded),
                     oldh[:,:10],newh[:,:10],newh[:,16:21]],1)
        info=dict(initial=initial,relaxed=expanded,target=expanded,features=features)
        return dict(previous=old,guarded=initial,expanded=expanded,study=study,loose=loose),info,(a,b,v,confidence)
    @torch.no_grad()
    def choose(self,x,z,r,q):
        return self.proposals(x,z,r,q)[0]["guarded"]
