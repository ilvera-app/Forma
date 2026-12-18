"""Live single-writer practice. No evaluator, benchmark generator or score imports."""
from __future__ import annotations

import argparse
import io
import json
from pathlib import Path
import tempfile

import torch

from forma.paths import STATE, HOME, component_name, read, require, atomic, sha
from .autonomous_learning import Learner
from .latent_judge import random_targets
from .raw_graph import GraphStream, RawGraph


class GraphLearner(Learner):
    """Use exactly the same observation, review and deployment rules for the graph."""

    def __init__(self,path=None,*,source=None,interval=120,capacity=5):
        super().__init__(source=source or GraphStream(max_depth=capacity),interval=interval)
        self._file=Path(path) if path is not None else None
        if self._file is not None and self._file.exists():
            require(source is None,"cannot reset a running stream")
            self._read_checkpoint()

    def save(self):
        if self._file is None:return
        def snapshot(model):
            return None if model is None else (len(model.layers),model.state_dict())
        with tempfile.TemporaryDirectory() as work:
            f=Path(work)/"graph.pt"
            self.student.save(f)
            raw=f.read_bytes()
        buf=io.BytesIO()
        torch.save(dict(format="raw-graph-1",version=self.policy.base.version,
             student=raw,teacher=snapshot(self.teacher),action=snapshot(self.action_model),
             seen=sorted(self.seen),hold=self.hold,effect_checks=self.effect_checks,
             log=self.log,interval=self.interval,updates=self.updates,last_review=self.last_review),buf)
        atomic(self._file,buf.getvalue())
        self._last_save=self.updates

    def _read_checkpoint(self):
        data=torch.load(self._file,map_location="cpu",weights_only=True)
        require(data["format"]=="raw-graph-1" and data["version"]==self.policy.base.version,
                "incompatible graph")
        with tempfile.TemporaryDirectory() as work:
            f=Path(work)/"graph.pt"
            f.write_bytes(data["student"])
            self.student=GraphStream.load(f)
        def model(record):
            if record is None:return None
            depth,state=record
            with torch.random.fork_rng(devices=[]):
                net=RawGraph(depth).eval()
                net.load_state_dict(state)
                return net
        self.teacher=model(data["teacher"])
        self.action_model=model(data["action"])
        self.seen=set(data["seen"])
        for attr in ("hold","effect_checks","log","interval","updates","last_review"):
            setattr(self,attr,data[attr])
        self._cached=None
        self._last_save=self.updates


def session(name,*,graph=False,cold=False):
    """Use a private working state. Never write into a frozen research snapshot."""
    arm="graph" if graph else "autonomous"
    path=STATE/"live-basis"/arm/(component_name(name)+".pt")
    cls=GraphLearner if graph else Learner
    if path.exists():
        require(not cold,"session exists, omit --cold to continue")
        return cls(path)
    if cold:return cls(path)
    records=read(HOME/"results"/"basis-stream"/arm/"log.json")
    f=STATE/"basis-stream"/arm/f"stage-{len(records)-1}.pt"
    require(sha(f)==records[-1]["sha" if graph else "snapshot"],"unexpected source weights")
    if graph:
        # The matched graph experiment trained a student only. It must earn its
        # first deployment on independent checks in this session.
        m=cls(path,source=GraphStream.load(f))
        # Reserve the original inputs against accidental duplicate practice.
        reference=STATE/"basis-stream/autonomous"/f.name
        require(sha(reference)==read(HOME/"results/basis-stream/autonomous/log.json")[-1]["snapshot"],
                "unexpected exposure history")
        m.seen=Learner(reference).seen
    else:
        m=cls(f)
        m._file=path
    m.save()
    return m


def practice(cursor,batch=12):
    """Unlabelled latent circuit parameters. Return only measured outcomes and judgments."""
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed((1173773+cursor*1019)%(1<<63))
        # Distinct signed inputs, sampled without replacement.
        ids=torch.rand(batch,4096).argsort(1)[:,:40]
        x=((ids[:,:,None]>>torch.arange(12))&1)*2.-1
        state=x
        for depth in range(int(torch.randint(1,5,()))):
            width=int(torch.randint(2,6,()))
            wiring=torch.randint(state.size(-1),(batch,1,8*width))
            data=state.gather(2,wiring.expand(-1,40,-1)).reshape(batch,40,8,width)
            index=(data>0).long()@(1<<torch.arange(width))
            gate=torch.rand(batch,8,1<<width)*2.-1
            signal=gate.gather(2,index.mT).mT
            factors=torch.randn(batch,1,8,width)
            signal=signal+torch.rand(batch,1,8).square()*(data*factors).sum(3)
            z=torch.where(signal>0,1.,-1.)
            state=torch.cat([state,z],2)
        return x,z,random_targets(z)


def generated(m,batches=None):
    """Stream without manual labeling. Reopening the session resumes the sequence."""
    while batches is None or batches>0:
        yield practice(len(m.seen))
        if batches is not None:batches-=1


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name")
    parser.add_argument("--graph",action="store_true",help="use the experimental raw observation learner")
    parser.add_argument("--cold",action="store_true",help="start the student from random weights once")
    budget=parser.add_mutually_exclusive_group(required=True)
    budget.add_argument("--batches",type=int)
    budget.add_argument("--continuous",action="store_true",help="continue until interrupted")
    args=parser.parse_args()
    require(args.continuous or args.batches>0,"positive practice budget")
    torch.set_num_threads(2)
    m=session(args.name,graph=args.graph,cold=args.cold)
    last=m.last_review
    try:
        for event in m.run(generated(m,args.batches),save_every=20):
            if event["review"]:
                print(json.dumps(event["review"]),flush=True)
                last=m.last_review
        if last!=m.last_review:print(json.dumps(m.log[-1]),flush=True)
        print(json.dumps(dict(contexts=len(m.seen),practice=m.student.worlds,
             updates=m.student.step,depth=len(m.student.net.layers),file=str(m._file))))
    except KeyboardInterrupt:
        # An interrupt can land inside an optimizer update. Never save a partial step.
        print("Stopped. Resume from the last complete checkpoint.",flush=True)


if __name__=="__main__":main()
