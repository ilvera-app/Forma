"""Conservative deployment of continually updated neural weights."""
from pathlib import Path
import copy
import torch
from forma.paths import read,sha,require
from .general_memory import learned,verified,D,P
from .continuous_coordinates import Protected

def checkpoint(stage=7):
    file=P/"protected"/f"step-{stage}.pt"
    require(sha(file)==read(D/"protected/log.json")[stage]["sha"],"shared weights changed")
    return Protected.load(file)

def guarded(stream,values):
    # A decision already supported by both models and the learned code is retained.
    # An additional learned change also needs effect and judgment agreement.
    candidate=stream.decisions(values)
    return torch.where(candidate==values["relaxed"],candidate,values["initial"])

class VerifiedCoordinates:
    def __init__(self,path=None):
        self.model=learned()
        self.path=None if path is None else Path(path)
        self.stream=Protected.load(self.path)if self.path is not None and self.path.exists()else checkpoint()
    @torch.no_grad()
    def choose(self,x,z,r,q):
        return guarded(self.stream,self.model.features(x,z,r,q))
    def observe(self,practice,checks):
        a,b=verified(self.model,practice),verified(self.model,checks)
        require(not (practice[0][:,None]==checks[0][None]).all((2,3)).any(),"practice and check overlap")
        proposal=copy.deepcopy(self.stream)
        entry=proposal.update(a,b)
        if self.path is not None:proposal.save(self.path)
        self.stream=proposal
        return entry
