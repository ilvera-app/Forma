"""A probability law over linked outcomes for the same request."""
from pathlib import Path
import sys
D = Path(__file__).resolve().parent
I = D.parent
sys.path.insert(0, str(I/'assurance'))
from features import Encoder, minibatch, batch, words, torch, nn, F

# Four counterfactual records, all matching the object, content and reference.
# Index 0 is exact, 1 changes time, 2 changes person, 3 changes both.
BITS = ((torch.arange(16)[:,None] >> torch.arange(4)) & 1).float()
LABELS = ('personal','shared','timed','clarify')
LINKS = torch.tensor([3,15,1,0])


class Forecast(nn.Module):
    def __init__(self, mode):
        super().__init__()
        self.mode = mode
        self.encode = nn.Sequential(nn.Dropout(.18),nn.Linear(768,96),nn.GELU(),nn.Dropout(.20))
        self.attend = nn.Linear(96,8)
        self.value = nn.Linear(96,8*12)
        self.read = nn.Linear(96, 16 if mode == 'joint' else 4)

    def forward(self, x, mask):
        v = self.encode(x * 16)
        weights = self.attend(v).masked_fill(~mask[:,:,None], -1e5).softmax(1)
        pooled = (weights[...,None] * self.value(v).unflatten(-1,(8,12))).sum(1)
        return self.read(pooled.flatten(1))

    def loss(self, scores, target):
        if self.mode == 'direct':
            return F.cross_entropy(scores, target)
        law = F.one_hot(LINKS[target],16).float()
        if self.mode == 'individual':
            return F.binary_cross_entropy_with_logits(scores, law @ BITS)
        logp = F.log_softmax(scores,1)
        # Forecast the full response plus lower-dimensional projections. Codes are
        # observed response vectors. No names for clusters enter this objective.
        same = (law @ BITS)[:,None,:] == BITS[None,:,:]
        logmass = torch.logsumexp(logp[:,:,None].masked_fill(~same,-torch.inf),dim=1)
        return -(law*logp).sum(1).mean() - logmass.mean()

    def law(self, scores):
        if self.mode == 'direct':
            return F.softmax(scores,1) @ F.one_hot(LINKS,16).float()
        if self.mode == 'individual':
            p = scores.sigmoid()[:,None,:]
            return torch.where(BITS.bool(), p, 1-p).prod(-1)
        return scores.softmax(1)


def load(path):
    models = {}
    for key, states in torch.load(path, weights_only=True,map_location='cpu').items():
        models[key] = []
        for state in states:
            m = Forecast(key.split('-')[0])
            m.load_state_dict(state)
            models[key].append(m.eval())
    return models


@torch.inference_mode()
def predict(models, vectors):
    x, mask = batch(vectors)
    return {key:torch.stack([m.law(m(x,mask)) for m in group]).mean(0)
            for key,group in models.items()}


def decide(p):
    # Fixed loss: an unsupported assertion costs four missed requests.
    # An unrepresented answer remains open.
    winner = int(p.argmax())
    return winner if winner in (1,3,15) and p[winner].item() >= .80 else 0


def disclose(code):
    return LABELS[LINKS.tolist().index(code)]
