"""A resumable practice teacher driven by measured learning progress.

The curriculum adjusts the distribution of simulation parameters. A step
uses one draw, never trying different solutions or different lesson outcomes.
"""
from __future__ import annotations

import argparse
import io
import json
from pathlib import Path
import tempfile

import torch
import torch.nn.functional as F

from .autonomous_learning import Learner
from .learning_engine import _identity
from .latent_judge import random_targets
from forma.paths import STATE, HOME, component_name, require, read, sha, atomic


def lesson(step,location,seed=8862157,batch=12):
    """Eight additional consequences are private to the practice teacher."""
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(seed+step*65537)
        noise=torch.randn(2)
        params=(noise+location).sigmoid()
        depth=1+int(4*params[0])
        width=2+int(4*params[1])
        ids=torch.rand(batch,4096).argsort(1)[:,:48]
        x=((ids[:,:,None]>>torch.arange(12))&1)*2.-1
        state=x
        for _ in range(depth):
            wiring=torch.randint(state.size(-1),(batch,1,8*width))
            data=state.gather(2,wiring.expand(-1,48,-1)).reshape(batch,48,8,width)
            index=(data>0).long()@(1<<torch.arange(width))
            gate=torch.rand(batch,8,1<<width)*2.-1
            signal=gate.gather(2,index.mT).mT
            factors=torch.randn(batch,1,8,width)
            signal=signal+torch.rand(batch,1,8).square()*(data*factors).sum(3)
            z=torch.where(signal>0,1.,-1.)
            state=torch.cat([state,z],2)
        return x,z,random_targets(z[:,:40]),noise


class Practice:
    """A teacher, student, reviews and RNG position in one atomic checkpoint."""

    def __init__(self,file,*,cold=False,adaptive=True,seed=8862157):
        self.file=Path(file)
        self.step=0
        self.seed=seed
        self.adaptive=adaptive
        self.location=torch.zeros(2)
        self.reward=0.
        self.scale=.02
        self.momentum=torch.zeros(2)
        self.trace=[]
        if self.file.exists():
            require(not cold,"session exists, omit --cold on resume")
            obj=torch.load(self.file,map_location="cpu",weights_only=True)
            require(obj["format"]=="practice-1","unknown practice format")
            for k,v in obj["controller"].items():setattr(self,k,v)
            with tempfile.TemporaryDirectory() as work:
                f=Path(work)/"learner.pt"
                f.write_bytes(obj["learner"])
                self.model=Learner(f)
        elif cold:self.model=Learner()
        else:
            f=STATE/"basis-stream/autonomous/stage-7.pt"
            require(sha(f)==read(HOME/"results/basis-stream/autonomous/log.json")[-1]["snapshot"],
                    "training lock")
            self.model=Learner(f)
        self.model._file=None

    def save(self):
        with tempfile.TemporaryDirectory() as work:
            f=Path(work)/"learner.pt"
            self.model._file=f
            try:
                self.model.save()
                raw=f.read_bytes()
            finally:
                self.model._file=None
        controller={k:getattr(self,k)for k in ("step","seed","adaptive","location",
                                                 "reward","scale","momentum","trace")}
        buf=io.BytesIO()
        torch.save(dict(format="practice-1",controller=controller,learner=raw),buf)
        atomic(self.file,buf.getvalue())

    def advance(self):
        x,z,r,noise=lesson(self.step,self.location,self.seed)
        # Match the learner's input-only reservation rule. Guard contexts have
        # no influence on the curriculum gradient or the student's gradients.
        ids=[i for i,t in enumerate(x[:,:40]) if int(_identity(t)[:4],16)%8!=0]
        def probe():
            if not ids:return 0.
            p=self.model.student.predict(x[ids,:40],z[ids,:40],x[ids,40:])
            return float(F.softplus(-p*z[ids,40:]).mean())
        before=probe()
        result=self.model.observe(x[:,:40],z[:,:40],r,persist=False)
        require(len(ids)==result["train"],"guard partition")
        gain=before-probe()
        if self.adaptive and ids:
            # Score-function gradient for unit Gaussian draws. Smooth and cap
            # updates while keeping the variance fixed for continued exploration.
            direction=(gain-self.reward)/max(.001,self.scale)
            self.momentum=.9*self.momentum+.1*noise*max(-3.,min(3.,direction))
            self.location=(self.location+.045*self.momentum).clamp(-1.75,1.75)
            self.scale=.96*self.scale+.04*abs(gain-self.reward)
            self.reward=.96*self.reward+.04*gain
        self.step+=1
        self.trace.append((before,gain))
        self.trace=self.trace[-120:]
        return result

    def run(self,batches=None,save_every=20):
        require((batches is None or batches>0) and save_every>0,"invalid practice budget")
        while batches is None or batches>0:
            event=self.advance()
            if self.step%save_every==0 or event["review"] is not None:self.save()
            yield event
            if batches is not None:batches-=1
        self.save()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name")
    parser.add_argument("--cold",action="store_true")
    budget=parser.add_mutually_exclusive_group(required=True)
    budget.add_argument("--batches",type=int)
    budget.add_argument("--continuous",action="store_true")
    args=parser.parse_args()
    torch.set_num_threads(2)
    m=Practice(STATE/"self-practice"/(component_name(args.name)+".pt"),cold=args.cold)
    try:
        for event in m.run(args.batches):
            if event["review"] is not None or m.step%20==0:
                print(json.dumps(dict(batch=m.step,location=m.location.tolist(),
                    attempts=m.model.student.worlds,review=event["review"])),flush=True)
        print("Saved",m.file,flush=True)
    except KeyboardInterrupt:
        print("Stopped. Resume from the last complete checkpoint.",flush=True)


if __name__=="__main__":main()
