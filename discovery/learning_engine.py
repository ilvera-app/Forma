"""Single-writer learner. Real observations drive training, evaluation and checkpointing."""
from __future__ import annotations

import copy
import hashlib
import io
from pathlib import Path
import tempfile

import torch
import torch.nn.functional as F

from .adaptive_basis import AdaptiveBasis
from .basis_policy import ForecastPolicy
from .online_basis import as_observations
from forma.paths import atomic, require


def _identity(x):
    # No responses, predicted labels or answer lookup. Do not let a relabelled
    # repeat of a held-out input set migrate into gradient training.
    encoded = sorted((t > 0).byte().numpy().tobytes() for t in x)
    return hashlib.sha256(str(tuple(x.shape)).encode() + b"".join(encoded)).hexdigest()


def _challenge(x, z, r):
    # Preserve row order, omit duplicates and refuse inconsistent observations.
    _, inverse = x.unique(dim=0,return_inverse=True)
    ids = torch.arange(len(x))
    first = ids.new_full((int(inverse.max())+1,),len(x))
    first.scatter_reduce_(0,inverse,ids,"amin")
    require(torch.equal(z[first[inverse]],z) and torch.equal(r[first[inverse]],r),
            "contradictory duplicate")
    require(len(first)>=40,"need 40 distinct completed observations for a check")
    order=first.sort().values[:40]
    return tuple(t[order].clone() for t in (x,z,r))


class LearningEngine:
    """The training copy survives rejected promotions. choose() never trains.

    Training contexts may have different widths. The action interface and release
    checks use the 12-input, 8-effect, 2-judgment schema of the deployed policy.
    Checkpoints include the growing graph, optimizer, RNG, replay and checks.
    """
    def __init__(self, path=None, *, source=None, interval=80, max_depth=5):
        require(isinstance(interval,int) and interval>0,"invalid review interval")
        self.path=Path(path) if path is not None else None
        self.policy=ForecastPolicy()
        self.student=source if source is not None else AdaptiveBasis(max_depth=max_depth)
        self.interval=interval
        self.teacher=None
        self.seen=set()
        self.hold=[]
        self.log=[]
        self.updates=0
        self.last_review=0
        self._cached=None
        if self.path is not None and self.path.exists():
            require(source is None,"cannot reset an existing stream")
            self._restore()

    @torch.no_grad()
    def choose(self,x,z,r,q):
        from .coordinate_runtime import as_batch
        args=as_batch(x,z,r,q)
        if self.teacher is None:
            return self.policy.base.choose(*args)
        return self.policy.assess(self.teacher,*args)["guarded"]

    @torch.no_grad()
    def predict(self,x,z,q):
        if self.teacher is None:
            raise RuntimeError("no promoted effect model yet")
        x,z=as_observations(x,z)
        q=torch.as_tensor(q,dtype=torch.float32,device="cpu")
        if q.ndim==2:q=q[None]
        require(q.ndim==3 and len(x)==len(q) and x.size(2)==q.size(2)
                and bool((q.abs()==1).all()),"question schema")
        return self.teacher(x,z,q)

    def _pack(self):
        with tempfile.TemporaryDirectory() as folder:
            f=Path(folder)/"student.pt"
            self.student.save(f)
            student=f.read_bytes()
        teacher=None if self.teacher is None else (len(self.teacher.layers),self.teacher.state_dict())
        blob=io.BytesIO()
        torch.save(dict(version=self.policy.base.version,student=student,teacher=teacher,
                        seen=sorted(self.seen),hold=self.hold,log=self.log,interval=self.interval,
                        updates=self.updates,last_review=self.last_review),blob)
        return blob.getvalue()

    def save(self):
        if self.path is not None:atomic(self.path,self._pack())

    def _restore(self):
        from .growing_basis import GrowingBasis
        data=torch.load(self.path,map_location="cpu",weights_only=True)
        require(data["version"]==self.policy.base.version,"different base version")
        with tempfile.TemporaryDirectory() as folder:
            f=Path(folder)/"student.pt"
            f.write_bytes(data["student"])
            self.student=AdaptiveBasis.load(f)
        if data["teacher"] is not None:
            depth,state=data["teacher"]
            with torch.random.fork_rng(devices=[]):
                self.teacher=GrowingBasis(depth).eval()
                self.teacher.load_state_dict(state)
        self.seen=set(data["seen"])
        for attr in ("hold","log","interval","updates","last_review"):
            setattr(self,attr,data[attr])
        self._cached=None

    def _checks(self):
        if self._cached is None:
            x,z,r=[torch.stack(t)for t in zip(*self.hold)]
            self._cached=[]
            for j in range(0,len(x),24):
                u,y,v=x[j:j+24],z[j:j+24],r[j:j+24]
                args=u[:,:32],y[:,:32],v[:,:32],u[:,32:]
                ref=self.policy.context(*args)
                self._cached.append((args,ref,y[:,32:],(v[:,32:]>0).all(-1)))
        return self._cached

    @torch.no_grad()
    def _evaluate(self,net):
        actions,errors,hits=[],[],[]
        for data,ref,y,reward in self._checks():
            if net is None:
                choice=ref[0]
                # Assess a new general-purpose predictor against the prior
                # field without special linear-coordinate recovery.
                x,z,_,q=data
                base=self.policy.base.model.core.prior.encoder(x,z,q)
                value=self.policy.base.model.field(x,z,q,base)
            else:
                result=self.policy.assess(net,*data,reference=ref)
                choice,value=result["guarded"],result["effects"]
            actions.append(reward[torch.arange(len(choice)),choice])
            hits.append((value*y>0).all(2))
            errors.append(F.softplus(-value*y).mean((1,2)))
        return torch.cat(actions),torch.cat(hits),float(torch.cat(errors).mean())

    def review(self):
        require(len(self.hold)>0,"no independent checks")
        before,old,prior=self._evaluate(self.teacher)
        after,new,current=self._evaluate(self.student.net)
        losses=int((before&~after).sum())
        admit=not losses and current<prior and new.sum()>old.sum()
        if admit:
            self.teacher=copy.deepcopy(self.student.net).eval()
        entry=dict(step=self.student.step,depth=len(self.student.net.layers),
                   checks=len(before),actions_gained=int((~before&after).sum()),actions_lost=losses,
                   effects_gained=int((~old&new).sum()),effects_lost=int((old&~new).sum()),
                   before=int(old.sum()),proposed=int(new.sum()),n=old.numel(),
                   previous_loss=prior,loss=current,accepted=bool(admit))
        self.log.append(entry)
        self.last_review=self.updates
        return entry

    def observe(self,x,z,r=None,*,check=None,persist=True):
        """Learn from measured input/effect rows. No labels for hypothetical future actions.

        With judgments and 40 or more unique rows, reserve ~1/8 of contexts for
        checks automatically. Explicit check=True holds out the entire batch.
        """
        x,z=as_observations(x,z)
        if r is not None:
            r=torch.as_tensor(r,dtype=torch.float32,device="cpu").detach()
            if r.ndim==2:r=r[None]
            require(r.shape==(*x.shape[:2],2) and bool((r.abs()==1).all()),"judgment schema")
        ids=[_identity(t)for t in x]
        require(len(set(ids))==len(ids) and self.seen.isdisjoint(ids),"duplicate context")
        eligible=r is not None and x.size(1)>=40 and x.size(2)==12 and z.size(2)==8
        require(check is None or type(check) is bool,"invalid check flag")
        require(not check or eligible,"checks require the action schema")
        train,hold=[],[]
        for i,key in enumerate(ids):
            reserve=(eligible and int(key[:4],16)%8==0 and len(x[i].unique(dim=0))>=40
                     if check is None else check)
            if reserve:hold.append(_challenge(x[i],z[i],r[i]))
            else:train.append(i)
        update=None
        if train:
            update=self.student.update(x[train],z[train])
            self.updates+=1
        if hold:
            self.hold.extend(hold)
            self._cached=None
        self.seen.update(ids)
        result=None
        if self.hold and self.updates-self.last_review>=self.interval and self.updates>0:
            result=self.review()
        if persist:self.save()
        return dict(train=len(train),checks=len(hold),update=update,review=result)

    def run(self, source, *, save_every=25):
        """Consume an iterator of verified batches until it stops yielding."""
        require(save_every>0,"checkpoint interval")
        for i,packet in enumerate(source,1):
            event=self.observe(*packet,persist=False)
            if i%save_every==0 or event["review"] is not None:self.save()
            yield event
        if self.hold and self.updates and self.updates!=self.last_review:self.review()
        self.save()
