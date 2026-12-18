"""Protect the deployed action from harmful neural updates in shared feature space."""
import io,copy,torch
from torch import nn
import torch.nn.functional as F
from .coordinate_stream import Trust,Stream
from forma.paths import atomic,require

class Change(nn.Module):
    """Distill a two-output risk estimator into an editable neural margin."""
    def __init__(self,source):
        super().__init__()
        self.source=copy.deepcopy(source).eval()
        self.register_buffer("correction",torch.zeros(39,39,dtype=torch.float64))

    def inputs(self,h):
        u=torch.cat([h,torch.ones_like(h[:,:1])],1).double()
        # Shared second moments. The number of parameters is independent of
        # how many observations are retained. The inference path has no replay data.
        u=F.normalize(u,dim=1)
        return u

    def margin(self,h):
        yes,harm=F.logsigmoid(self.source(h)).unbind(-1)
        u=self.inputs(h)
        raw=torch.minimum(yes-yes.new_tensor(.35).log(),yes-harm-yes.new_tensor(60.).log())
        return raw.double()+(u@self.correction*u).sum(1)

    @torch.no_grad()
    def protect(self,h,desired):
        if not len(h):return
        u=self.inputs(h)
        normal=(u[:,:,None]*u[:,None]).flatten(1)
        v=self.correction.view(-1)
        prior=self.margin(h)
        sign=desired.double()*2.-1
        # Orthogonal projection onto previously successful decision half-spaces.
        for _ in range(40):
            gap=.015-sign*(prior+normal@v)
            wrong=(gap>0).nonzero().flatten()
            if not len(wrong):break
            for i in wrong:
                delta=(.015-sign[i]*(prior[i]+normal[i]@v)).clamp_min(0)
                v.add_(normal[i]*sign[i]*delta)

class Protected(Stream):
    @staticmethod
    def accept(net,h):
        if isinstance(net,Change):return net.margin(h)>0
        return Stream.accept(net,h)

    def revise(self,training,guard,steps=160):
        # The student and replay continue even if its direct promotion fails.
        original=self.teacher
        entry=super().update(training,guard,steps)
        raw=entry.copy()
        h,old,new,eligible=self.combine(self.guards)
        with torch.no_grad():
            before=self.accept(original,h)
            prior=torch.where(before&eligible,new,old)
            keep=eligible&prior&(old!=new)
            proposal=Change(self.student)
            proposal.protect(h[keep],before[keep])
            choices=self.accept(proposal,h)
            after=torch.where(choices&eligible,new,old)
            gains=int((after&~prior).sum())
            losses=int((prior&~after).sum())
            admit=gains>0 and losses==0
            self.teacher=proposal if admit else original
            entry.update(raw_gains=raw["gains"],raw_losses=raw["losses"],gains=gains,losses=losses,
                         constraints=int(keep.sum()),accepted=admit,after=int((after if admit else prior).sum()))
        return entry

    def update(self,training,guard,steps=160):
        return self.revise(training,guard,steps)

    @classmethod
    def load(cls,file):
        data=torch.load(file,map_location="cpu",weights_only=True)
        s=cls()
        s.student.load_state_dict(data["net"])
        if data["teacher"]is not None:
            s.teacher=Change(s.student)
            s.teacher.load_state_dict(data["teacher"])
        s.optimizer.load_state_dict(data["optimizer"])
        s.bank=data["bank"]
        s.guards=data["guards"]
        s.rng.set_state(data["rng"])
        s.seen=data["seen"]
        s.log=data["log"]
        return s
