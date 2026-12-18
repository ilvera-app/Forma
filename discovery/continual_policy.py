"""Neural V1 policy with a fixed safety check and persistent, revisable experience."""
from pathlib import Path
import copy
import hashlib
import io
import torch

from forma.paths import STATE, HOME, atomic, read, require, sha
from .coordinate_runtime import NeuralMemory, as_batch, fingerprint
from .coordinate_revision import RevisingEvidence
from .coordinate_stream import record

DATA = STATE / "coordinate-v1"
REPORT = HOME / "results/coordinate-v1"


def decision(evidence, actions, info):
    """Allow a learned change only when the second confidence check agrees."""
    active = evidence.act(info)
    return torch.where(active == actions["study"], active, actions["guarded"])


class ContinualPolicy:
    """One local writer. Do not mix independent evaluation data into the learning stream."""

    def __init__(self, path=None):
        self.path = None if path is None else Path(path)
        memory = NeuralMemory()
        self.model = memory.model
        self.evidence = RevisingEvidence()
        initial = DATA / "revision/updated.pt"
        require(sha(initial) == read(REPORT / "revision/scores.json")["sha"], "base weights changed")
        self.version = hashlib.sha256((memory.version + sha(initial)).encode()).hexdigest()
        self.ids = set()
        self.constraints = None
        if self.path is not None and self.path.exists():
            saved = torch.load(self.path, weights_only=True, map_location="cpu")
            require(saved["version"] == self.version, "unexpected policy version")
            self.evidence.load_state_dict(saved["state"])
            self.ids = set(saved["ids"])
            self.constraints = saved["constraints"]
        else:
            self.evidence.load_state_dict(torch.load(initial, weights_only=True, map_location="cpu"))
        require(all(bool(t.isfinite().all()) for t in self.evidence.buffers()), "invalid weights")

    def _training_constraints(self):
        if self.constraints is not None:
            return self.constraints
        # These are retained activation vectors, only needed during learning.
        rows = []
        for i, stage in enumerate(read(REPORT / "correction/replay.json")["stages"]):
            file = DATA / "correction" / f"verified-{i}.pt"
            require(sha(file) == stage["sha"], "practice history changed")
            rows.append(torch.load(file, weights_only=True, map_location="cpu"))
        return tuple(torch.cat(t) for t in zip(*rows))

    @torch.inference_mode()
    def choose(self, x, z, r, q):
        """Return a zero-based choice for each task. Only public observations enter this method."""
        actions, info, _ = self.model.proposals(*as_batch(x, z, r, q))
        return decision(self.evidence, actions, info)

    @torch.no_grad()
    def observe(self, x, z, r, q, actual):
        """Learn from the observed judgments of a completed episode, supplied by a trusted source."""
        packet = as_batch(x, z, r, q, actual)
        actions, info, _ = self.model.proposals(*packet[:4])
        data = record(info, packet[4])
        ids = fingerprint(packet)
        require(len(set(ids)) == len(ids) and self.ids.isdisjoint(ids), "episode already observed")
        h, old, new, changed = data
        relevant = changed & (h[:, 6] > .5) & (old != new)
        past, labels = self._training_constraints()
        valid = self.evidence.accept(past) == labels
        proposed = copy.deepcopy(self.evidence)
        report = proposed.update(data)
        constraints = torch.cat([past, h[relevant]]), torch.cat([labels, new[relevant]])
        report["revision"] = proposed.revise(*constraints)
        regressions = int((valid & (proposed.accept(past) != labels)).sum())
        report["prior_losses"] = regressions
        report["accepted"] = regressions == 0
        if regressions:
            proposed = self.evidence
        seen = self.ids.union(ids)
        if self.path is not None:
            buf = io.BytesIO()
            torch.save(dict(version=self.version, state=proposed.state_dict(),
                            constraints=constraints, ids=sorted(seen)), buf)
            atomic(self.path, buf.getvalue())
        self.ids, self.constraints, self.evidence = seen, constraints, proposed
        return report
