"""An event-driven model. Training, evaluation, deployment and persistence are separate."""
from __future__ import annotations

import copy
import io
import tempfile
from pathlib import Path
import torch

from .adaptive_basis import AdaptiveBasis
from .growing_basis import GrowingBasis
from .learning_engine import LearningEngine, _identity
from .online_basis import as_observations
from .coordinate_runtime import as_batch
from forma.paths import require, atomic


class Learner(LearningEngine):
    """Single writer. Consume observed records continuously, never train on inference.

    With only inputs and effects, self-supervise by hiding a subset of the
    measurements. Optional judgments additionally permit action validation.
    """

    def __init__(self, path=None, *, source=None, interval=120, capacity=5):
        self.effect_checks=[]
        self.action_model=None
        self._file=Path(path) if path is not None else None
        self._last_save=0
        super().__init__(None,source=source or AdaptiveBasis(initial=3,max_depth=capacity),
                         interval=interval)
        if self._file is not None and self._file.exists():
            require(source is None,"cannot reset a running stream")
            self._read_checkpoint()

    def _read_checkpoint(self):
        blob=torch.load(self._file,map_location="cpu",weights_only=True)
        require(blob["format"]==1,"unsupported stream")
        with tempfile.TemporaryDirectory() as work:
            self.path=Path(work)/"core.pt"
            self.path.write_bytes(blob["core"])
            self._restore()
            self.path=None
        self.effect_checks=blob["effect_checks"]
        self.action_model=None
        if blob["action"] is not None:
            depth,weights=blob["action"]
            with torch.random.fork_rng(devices=[]):
                self.action_model=GrowingBasis(depth).eval()
                self.action_model.load_state_dict(weights)
        self._last_save=self.updates

    def save(self):
        if self._file is not None:
            checkpoint=None if self.action_model is None else (
                len(self.action_model.layers),self.action_model.state_dict())
            buf=io.BytesIO()
            torch.save(dict(format=1,core=self._pack(),action=checkpoint,
                            effect_checks=self.effect_checks),buf)
            atomic(self._file,buf.getvalue())
            self._last_save=self.updates

    @torch.no_grad()
    def choose(self,x,z,r,q):
        args=as_batch(x,z,r,q)
        if self.action_model is None:return self.policy.base.choose(*args)
        return self.policy.assess(self.action_model,*args)["guarded"]

    @torch.no_grad()
    def predict(self,x,z,q):
        if self.teacher is not None:
            return super().predict(x,z,q)
        x,z=as_observations(x,z)
        q=torch.as_tensor(q,dtype=torch.float32,device="cpu")
        if q.ndim==2:q=q[None]
        require(q.ndim==3 and len(x)==len(q) and x.size(2)==q.size(2)
                and bool((q.abs()==1).all()),"question schema")
        base=self.policy.base.model
        return base.field(x,z,q,base.core.prior.encoder(x,z,q))

    @torch.no_grad()
    def _outcomes(self,net):
        exact=[]
        costs=[]
        fields=self.policy.base.model
        def add(pred,t):
            exact.append((pred*t>0).all(-1).flatten())
            costs.append(torch.nn.functional.softplus(-pred*t).flatten())
        def collect(x,z,q,t):
            if net is not None:
                value=net(x,z,q)
            else:
                base=fields.core.prior.encoder(x,z,q)
                value=fields.field(x,z,q,base)
            add(value,t)
        if self.hold:
            for data,ref,t,success in self._checks():
                x,z,_,q=data
                # Use the deployed release effects as the in-schema incumbent.
                if net is None:add(ref[2],t)
                else:collect(x,z,q,t)
        for x,z in self.effect_checks:
            k=min(8,x.size(1)//4)
            collect(x[:,:-k],z[:,:-k],x[:,-k:],z[:,-k:])
        return torch.cat(exact),float(torch.cat(costs).mean())

    @torch.no_grad()
    def _decisions(self,net):
        if not self.hold:return torch.empty(0,dtype=torch.bool)
        hits=[]
        for data,ref,t,reward in self._checks():
            chosen=ref[0] if net is None else self.policy.assess(
                net,*data,reference=ref)["guarded"]
            hits.append(reward[torch.arange(len(chosen)),chosen])
        return torch.cat(hits)

    def review(self):
        require(self.hold or self.effect_checks,"no checks yet")
        old,pre=self._outcomes(self.teacher)
        new,post=self._outcomes(self.student.net)
        before=self._decisions(self.action_model)
        now=self._decisions(self.student.net)
        action_gain=int((now&~before).sum())
        action_loss=int((~now&before).sum())
        publish_effects=bool(post<pre and new.sum()>old.sum())
        publish_actions=bool(action_gain>0 and action_loss==0)
        if publish_effects:self.teacher=copy.deepcopy(self.student.net).eval()
        if publish_actions:self.action_model=copy.deepcopy(self.student.net).eval()
        result=dict(step=self.student.step,depth=len(self.student.net.layers),
                    checks=len(before),actions_gained=action_gain,actions_lost=action_loss,
                    effects_gained=int((new&~old).sum()),effects_lost=int((old&~new).sum()),
                    before=int(old.sum()),proposed=int(new.sum()),n=old.numel(),
                    previous_loss=pre,loss=post,accepted=publish_effects,actions_accepted=publish_actions)
        self.log.append(result)
        self.last_review=self.updates
        return result

    def observe(self,x,z,r=None,*,check=None,persist=True):
        x,z=as_observations(x,z)
        if r is not None and (x.size(1)<40 or x.size(2)!=12 or z.size(2)!=8):
            scores=torch.as_tensor(r)
            if scores.ndim==2:scores=scores[None]
            require(scores.shape==(*x.shape[:2],2) and bool((scores.abs()==1).all()),"judgment schema")
            r=None
        if r is not None:
            result=super().observe(x,z,r,check=check,persist=False)
        else:
            require(check is None or type(check) is bool,"invalid check flag")
            keys=[_identity(t)for t in x]
            require(len(keys)==len(set(keys)) and self.seen.isdisjoint(keys),"duplicate context")
            test=[i for i,k in enumerate(keys) if (int(k[:4],16)%8==0 and len(x[i].unique(dim=0))==len(x[i]) if check is None else check)]
            train=[i for i in range(len(x)) if i not in test]
            # An input in a held-out query must never be visible in its support.
            if test:
                require(all(len(x[i].unique(dim=0))==len(x[i]) for i in test),
                        "checks need distinct observations")
            update=None
            if train:
                update=self.student.update(x[train],z[train])
                self.updates+=1
            if test:self.effect_checks.append((x[test].clone(),z[test].clone()))
            self.seen.update(keys)
            result=dict(train=len(train),checks=len(test),update=update,review=None)
        if (self.hold or self.effect_checks) and self.updates-self.last_review>=self.interval:
            result["review"]=self.review()
        if persist:self.save()
        return result

    def run(self,source,*,save_every=25):
        """Consume any iterable of (x, z) or (x, z, judgments) batches."""
        require(save_every>0,"checkpoint interval")
        for i,packet in enumerate(source,1):
            event=self.observe(*packet,persist=False)
            if i%save_every==0 or event["review"] is not None:self.save()
            yield event
        if (self.hold or self.effect_checks) and self.updates!=self.last_review:
            self.review()
        self.save()
