"""Action interface for a new effect model and the previously deployed policy."""
import torch
import torch.nn.functional as F
from .continual_policy import ContinualPolicy, decision


class ForecastPolicy:
    def __init__(self, base=None):
        self.base = ContinualPolicy() if base is None else base

    @torch.no_grad()
    def context(self, x, z, r, q):
        actions, info, (_,_,estimate,_) = self.base.model.proposals(x,z,r,q)
        current = decision(self.base.evidence, actions, info)
        return current, actions["previous"], estimate

    @torch.no_grad()
    def assess(self, net, x, z, r, q, reference=None):
        current, previous, estimate = self.context(x,z,r,q) if reference is None else reference
        # The questions never take part in the calibration calculation.
        hold = net(x[:,:24], z[:,:24], x[:,24:])
        truth = z[:,24:]
        correct = (hold * truth > 0).all(-1).float().mean(1)
        cost = F.softplus(-hold * truth).mean((1,2))
        pred = net(x,z,q)
        core = self.base.model.core
        belief = torch.tanh(.5*pred)
        first = core.judge.predict(z,r,belief)
        second = core.prior.goals.predict(z,r,r,belief)
        votes = torch.stack([first,second],-1)
        raw = F.logsigmoid(votes).sum((2,3)).argmax(1)
        # Temper extrapolation by the observed reliability on a reserved prefix split.
        # The less restrictive path is recorded as a diagnostic only.
        available = current == previous
        certain = (correct >= .5) & (cost < .24)
        reliable = (F.logsigmoid(pred.abs()).sum(2).exp() >= .65)
        strict = core.guard(current,votes,reliable,1.,1.)
        final = torch.where(available & certain,strict,current)
        loose = torch.where(available & (cost < .4),raw,current)
        return dict(previous=current, raw=raw, guarded=final, loose=loose,
                    effects=pred, baseline=estimate, cost=cost, support=correct)
