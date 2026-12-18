"""Monotone trust in a fixed, independently checked proposal. Bounded persistent state."""
import io,copy
import torch
from torch import nn
import torch.nn.functional as F
from forma.paths import require,atomic
from .general_memory import learned,verified

class Evidence(nn.Module):
    """Learn a quadratic form in neural features from action-level consequences."""
    def __init__(self):
        super().__init__()
        self.register_buffer("votes",torch.zeros(76,76,dtype=torch.float64))
        self.register_buffer("opposition",torch.zeros_like(self.votes))
        self.register_buffer("counts",torch.zeros(4,dtype=torch.long))

    def embed(self,h):
        # Keep distinct directions for strong and weak activities.
        x=h.double()
        return F.normalize(torch.cat([x.tanh(),(x-.5).tanh()],1),dim=1)

    def forward(self,h):
        x=self.embed(h)
        return (x@self.votes*x).sum(1)

    def accept(self,h):
        # One episode contributes at most one unit after removing harmful directions.
        return (h[:,6]>.5)&(self(h)>=4.)

    def act(self,values):
        # Candidate, fallback and representation are frozen throughout this version.
        return torch.where(self.accept(values["features"]),values["relaxed"],values["initial"])

    @torch.no_grad()
    def update(self,record):
        h,old,new,changed=record
        require(h.shape==(len(h),38)and torch.isfinite(h).all() and len(h)>0
                and all(t.shape==(len(h),) and t.dtype==torch.bool for t in (old,new,changed)),"evidence schema")
        eligible=changed&(h[:,6]>.5)
        good=eligible&new&~old
        bad=eligible&old&~new
        before=self.accept(h)
        x=self.embed(h)
        # A past harmful direction should receive no new support. Store its
        # span, not the rows, answers or environment keys.
        opposition=self.opposition+x[bad].mT@x[bad]
        eig,basis=torch.linalg.eigh(opposition)
        free=basis[:,eig<1e-10]
        positive=(x[good]@free)@free.mT
        positive=F.normalize(positive,dim=1,eps=1.e-6)
        delta=positive.mT@positive
        require(torch.isfinite(delta).all(),"nonfinite support")
        self.votes.add_(delta)
        self.opposition.copy_(opposition)
        self.counts+=torch.tensor([len(h),int(good.sum()),int(bad.sum()),1])
        after=self.accept(h)
        return dict(seen=int(self.counts[0]),support=int(good.sum()),conflicts=int(bad.sum()),
            added_mass=float(delta.trace()),free=int(free.size(1)),new=int((after&~before).sum()),
            previous_errors=int((before&bad).sum()))

class PersistentCoordinates:
    def __init__(self,model=None,evidence=None):
        self.model=learned()if model is None else model
        self.evidence=Evidence()if evidence is None else evidence
    @torch.no_grad()
    def choose(self,x,z,r,q):
        return self.evidence.act(self.model.features(x,z,r,q))
    def observe(self,episode,path):
        proposal=copy.deepcopy(self.evidence)
        result=proposal.update(verified(self.model,episode))
        store(proposal,path)
        self.evidence=proposal
        return result

def store(net,path):
    blob=io.BytesIO()
    torch.save(net.state_dict(),blob)
    atomic(path,blob.getvalue())

def restore(path):
    out=Evidence()
    out.load_state_dict(torch.load(path,weights_only=True,map_location="cpu"))
    require(all(torch.isfinite(v).all()for v in out.buffers()),"invalid memory")
    return out
