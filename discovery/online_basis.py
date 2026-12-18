"""Continuous representation learning on observed input/effect records."""
import copy
import io
import torch
import torch.nn.functional as F

from .growing_basis import GrowingBasis
from forma.paths import require, atomic


def as_observations(x, z):
    x, z = [torch.as_tensor(v, dtype=torch.float32, device="cpu").detach() for v in (x,z)]
    if x.ndim == 2:
        x, z = x[None], z[None]
    require(x.ndim == z.ndim == 3 and x.shape[:2] == z.shape[:2] and len(x) > 0
            and x.size(1) >= 12 and x.size(2) >= 2 and z.size(2) > 0,
            "need aligned contexts with at least twelve observations")
    require(all(bool((v.abs() == 1).all()) for v in (x,z)), "signed outcomes only")
    return x, z


class BasisStream:
    """Changing input and output widths share one learned generator stack.

    A batch is one update. New stages can consume raw inputs and axes generated
    by all earlier stages. A layer is added after sustained pre-update error,
    if it fits the configured depth budget. No candidate operators are tried.
    """

    def __init__(self, seed=184071, max_depth=5, initial=1, grow=True, reuse=True):
        self.settings = dict(seed=seed, max_depth=max_depth, initial=initial, grow=grow, reuse=reuse)
        require(1 <= initial <= max_depth, "invalid capacity")
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(seed)
            self.net = GrowingBasis(initial, reuse=reuse)
        self.rng = torch.Generator().manual_seed(seed+7)
        self.optimizer = self._optimizer()
        self.recent = []
        self.history = []
        self.born = []
        self.age = 0
        self.step = self.worlds = 0
        self.replay = []

    def _optimizer(self):
        params = self.net.layers[-1].parameters() if self.settings["grow"] else self.net.parameters()
        return torch.optim.AdamW(params, lr=.004)

    def _expand(self):
        # Keep the older representation available exactly as it was.
        for p in self.net.parameters():
            p.requires_grad_(False)
            p.grad = None
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(self.settings["seed"] + 991*len(self.net.layers))
            self.net.extend()
            # New outputs start as an exact identity update.
            tail = self.net.layers[-1].readout[-1]
            torch.nn.init.zeros_(tail.weight)
            torch.nn.init.zeros_(tail.bias)
        self.optimizer = self._optimizer()
        self.born.append(self.step)
        self.age = 0

    def _record(self, loss):
        self.recent.append(loss)
        if len(self.recent) < 80:
            return False
        mean = sum(self.recent) / len(self.recent)
        self.recent.clear()
        self.history.append(mean)
        if (self.settings["grow"] and self.age >= 320 and len(self.net.layers) < self.settings["max_depth"]
                and mean > .05 and mean >= .97 * sum(self.history[-4:-2]) / 2):
            self._expand()
            return True
        return False

    def update(self, x, z):
        x, z = as_observations(x, z)
        batch, n, _ = x.shape
        # The target is a real observation hidden from the generator on this pass.
        keep = n - min(8, n // 4)
        match = [row for row in self.replay if row[0].shape[1:] == x.shape[1:]
                 and row[1].size(2) == z.size(2)]
        if match:
            old = match[int(torch.randint(len(match), (1,), generator=self.rng))]
            take = min(len(old[0]), max(1, batch//4))
            ix = torch.randperm(len(old[0]), generator=self.rng)[:take]
            u, v = torch.cat([x,old[0][ix]]), torch.cat([z,old[1][ix]])
        else:
            u, v = x, z
        order = torch.rand(len(u),n,generator=self.rng).argsort(1)
        u,v = [s.gather(1,order[:,:,None].expand_as(s)) for s in (u,v)]
        h, y, q, t = u[:,:keep],v[:,:keep],u[:,keep:],v[:,keep:]
        distinct = ~(h[:,:,None] == q[:,None]).all(3).any(1)
        require(bool(distinct[:batch].any()),"no new holdout rows")
        depth = len(self.net.layers)
        self.optimizer.zero_grad(set_to_none=True)
        pred = self.net(h,y,q,detach_before=depth-1 if self.settings["grow"] else 0)
        error = F.softplus(-pred*t).mean(2)
        loss = error[distinct].mean()
        measured = float(error[:batch][distinct[:batch]].mean().detach())
        loss.backward()
        torch.nn.utils.clip_grad_norm_(self.net.parameters(), 1., error_if_nonfinite=True)
        self.optimizer.step()
        self.step += 1
        self.age += 1
        self.worlds += batch
        slot = int(torch.randint(self.step, (1,), generator=self.rng))
        if len(self.replay) < 64:
            self.replay.append((x.clone(),z.clone()))
        elif slot < 64:
            self.replay[slot] = (x.clone(),z.clone())
        return dict(step=self.step, worlds=self.worlds, pre_update_loss=measured,
                    extended=self._record(measured), depth=len(self.net.layers))

    @torch.no_grad()
    def predict(self,x,z,q):
        x,z=as_observations(x,z)
        q=torch.as_tensor(q,device="cpu",dtype=torch.float32)
        if q.ndim==2:q=q[None]
        require(q.ndim==3 and len(x)==len(q) and x.size(2)==q.size(2)
                and bool((q.abs()==1).all()),"questions must match observed inputs")
        return self.net(x,z,q)

    def save(self,path):
        buf=io.BytesIO()
        torch.save(dict(settings=self.settings, net=self.net.state_dict(), depth=len(self.net.layers),
                        optimizer=self.optimizer.state_dict(), rng=self.rng.get_state(), replay=self.replay,
                        history=self.history, recent=self.recent, born=self.born,
                        step=self.step, worlds=self.worlds, age=self.age),buf)
        atomic(path,buf.getvalue())

    @classmethod
    def load(cls,path):
        d=torch.load(path,map_location="cpu",weights_only=True)
        s=cls(**d["settings"])
        while len(s.net.layers)<d["depth"]:
            s._expand()
        s.net.load_state_dict(d["net"])
        s.optimizer.load_state_dict(d["optimizer"])
        s.rng.set_state(d["rng"])
        for name in ("replay","history","recent","born","step","worlds","age"):
            setattr(s,name,d[name])
        return s
