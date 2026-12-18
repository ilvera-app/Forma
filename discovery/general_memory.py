"""Persistent neural action policy. Updates are driven by completed, verified episodes."""
from pathlib import Path
import copy
import torch
from forma.paths import STATE,HOME,read,sha,require
from .coordinate_stream import Experience,Stream,record
from .coordinate_policy import Coordinates
from .emergent_field import Emergent

D=HOME/"results/coordinate-v1"
P=STATE/"coordinate-v1"

def weights(folder,metadata,file,key):
    p=STATE/folder/file
    require(sha(p)==read(HOME/"results"/folder/metadata)["sha"],"weight mismatch")
    state=torch.load(p,weights_only=True,map_location="cpu")
    return state[key]if key else state

def learned():
    m=Experience(Coordinates(),Emergent())
    m.core.prior.load_state_dict(weights("experience","partner.json","partner.pt",None))
    m.core.reader.load_state_dict(weights("coordinate-v1","reader-1800.json","reader-1800.pt","net"))
    m.core.judge.load_state_dict(weights("coordinate-v1","judge-3200.json","judge-3200.pt","net"))
    m.field.load_state_dict(weights("coordinate-v1/adaptive","2400.json","2400.pt","net"))
    return m.requires_grad_(False).eval()

def deployed(stage=7):
    file=P/"stream"/f"step-{stage}.pt"
    require(sha(file)==read(D/"stream/log.json")[stage]["sha"],"stream checkpoint")
    return Stream.load(file)

def verified(m,episode):
    x,z,r,q,t=episode
    return record(m.features(x,z,r,q),t)

class GeneralMemory:
    def __init__(self,path=None):
        self.path=None if path is None else Path(path)
        self.model=learned()
        self.stream=Stream.load(self.path)if self.path is not None and self.path.exists()else deployed()

    @torch.no_grad()
    def choose(self,x,z,r,q,*,adaptive=False):
        if not adaptive:return self.model.core.choose(x,z,r,q)
        return self.stream.decisions(self.model.features(x,z,r,q))

    def observe(self,practice,checks):
        """Practice and checks are separate batches of (x, effects, judgments, q, observed judgments)."""
        a,b=verified(self.model,practice),verified(self.model,checks)
        require(not (practice[0][:,None]==checks[0][None]).all((2,3)).any(),"shared practice and check context")
        proposal=copy.deepcopy(self.stream)
        outcome=proposal.update(a,b)
        if self.path is not None:proposal.save(self.path)
        self.stream=proposal
        return outcome
