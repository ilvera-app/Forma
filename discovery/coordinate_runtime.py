"""Single-writer persistent runtime for the tested V1 interface. No benchmark imports."""
from pathlib import Path
import copy
import hashlib
import io
import torch

from forma.paths import STATE, HOME, atomic, read, require, sha
from .general_memory import learned, verified
from .coordinate_stream import record
from .implicit_coordinates import Implicit
from .orthogonal_evidence import Evidence, restore

ROOT = STATE / "coordinate-v1" / "orthogonal"
REPORT = HOME / "results" / "coordinate-v1" / "orthogonal"


def snapshot(stage=7):
    file = ROOT / f"step-{stage}.pt"
    require(sha(file) == read(REPORT / "log.json")[stage]["sha"], "unexpected shared weights")
    return restore(file)


def as_batch(*arrays):
    arrays = tuple(torch.as_tensor(t, device="cpu", dtype=torch.float32).detach() for t in arrays)
    if arrays[0].ndim == 2:
        arrays = tuple(t.unsqueeze(0) for t in arrays)
    return arrays


def fingerprint(context):
    """Deduplicate observations during learning only. No solutions are stored."""
    rows = torch.cat(context[:3], -1)
    result = []
    for support, queries in zip(rows, context[3], strict=True):
        raw = b"".join(sorted((v > 0).byte().numpy().tobytes() for v in support))
        raw += b"".join(sorted((v > 0).byte().numpy().tobytes() for v in queries))
        result.append(hashlib.sha256(raw).hexdigest())
    return result


class CoordinateMemory:
    """Use choose() on public data. Call observe() only on completed real episodes."""

    def __init__(self, path=None):
        self.path = Path(path) if path is not None else None
        self.model, self.memory, self.version = self._start()
        self.seen = set()
        if self.path is not None and self.path.exists():
            data = torch.load(self.path, weights_only=True, map_location="cpu")
            require(data["version"] == self.version, "memory belongs to another model")
            memory = Evidence()
            memory.load_state_dict(data["weights"])
            self._check_update(memory)
            self.memory = memory
            self.seen = set(data["ids"])

    def _start(self):
        return learned(), snapshot(), sha(REPORT / "log.json")

    def _record(self, episode):
        return verified(self.model, episode)

    def _check_update(self, candidate):
        for delta in (candidate.votes - self.memory.votes, candidate.opposition - self.memory.opposition):
            require(bool(torch.isfinite(delta).all()) and torch.allclose(delta, delta.mT)
                    and torch.linalg.eigvalsh(delta).min() >= -1e-8, "invalid evidence increment")
        require(bool((candidate.counts >= self.memory.counts).all()), "evidence count decreased")

    @torch.inference_mode()
    def choose(self, x, z, r, q):
        """One zero-based action index per context. Accepts single inputs or batches."""
        packet = as_batch(x, z, r, q)
        return self.memory.act(self.model.features(*packet))

    @torch.no_grad()
    def observe(self, x, z, r, q, actual):
        """Accumulate new evidence from verified judgments of all actions, with atomic persistence."""
        episode = as_batch(x, z, r, q, actual)
        data = self._record(episode)
        ids = fingerprint(episode)
        require(len(set(ids)) == len(ids) and self.seen.isdisjoint(ids), "episode already observed")
        memory = copy.deepcopy(self.memory)
        result = memory.update(data)
        self._check_update(memory)
        seen = self.seen.union(ids)
        if self.path is not None:
            buf = io.BytesIO()
            torch.save(dict(version=self.version, weights=memory.state_dict(), ids=sorted(seen)), buf)
            atomic(self.path, buf.getvalue())
        self.memory, self.seen = memory, seen
        return result


class NeuralMemory(CoordinateMemory):
    """The neural decoder and reliability head used by the final independent trial."""

    def _start(self):
        prior = learned()
        model = Implicit(prior.core, prior.field)
        p = ROOT.parent / "implicit"
        r = REPORT.parent / "implicit"
        require(sha(p / "trust.pt") == read(r / "trust.json")["sha"], "trust weights changed")
        model.trust.load_state_dict(torch.load(p / "trust.pt", weights_only=True, map_location="cpu"))
        file = p / "step-7.pt"
        require(sha(file) == read(r / "log.json")[-1]["sha"], "initial evidence changed")
        version = hashlib.sha256((sha(r / "log.json")+sha(r / "trust.json")+sha(r / "protocol.json")).encode()).hexdigest()
        return model.requires_grad_(False).eval(), restore(file), version

    def _record(self, episode):
        _, info, _ = self.model.proposals(*episode[:4])
        return record(info, episode[4])

    @torch.inference_mode()
    def choose(self, x, z, r, q):
        _, info, _ = self.model.proposals(*as_batch(x, z, r, q))
        return self.memory.act(info)
