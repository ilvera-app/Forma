"""A common representation for sets of hypotheses about the same world.

The online reader is NumPy only. The learner exports this exact forward pass.
An edge's outcome is supplied by its source, never by its prediction.
"""
from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
import math
import numpy as np

from .paths import MODELS, atomic, key, read, require, sha

KINDS = ("locate", "compose", "works", "prefer", "preserve", "investigate", "repair")
WIDTH = 176
DEPTH = 48
VERSION = "relations.1"


def features(values):
    rows = np.asarray(values, dtype="f")
    if rows.ndim == 1:
        rows = rows[None]
    require(rows.ndim == 2 and 0 < len(rows) and rows.shape[1] <= WIDTH, "Invalid observation size")
    require(np.isfinite(rows).all(), "Nonfinite observation")
    if rows.shape[1] != WIDTH:
        rows = np.pad(rows, ((0, 0), (0, WIDTH - rows.shape[1])))
    return rows


def squash(a):
    x = np.asarray(a, dtype="f")
    return np.sign(x) * np.log1p(np.abs(x))


def sigmoid(x):
    return 1. / (1 + np.exp(-np.clip(x, -35., 35.)))


def normalized(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1.e-7)


def pack(path, **arrays):
    buffer = BytesIO()
    np.savez_compressed(buffer, **arrays)
    atomic(path, buffer.getvalue())


@dataclass(frozen=True)
class Reading:
    p: np.ndarray
    latent: np.ndarray
    logits: np.ndarray

    def order(self):
        return np.argsort(-self.logits, kind="stable")

    def snapshot(self, i):
        return dict(probability=float(self.p[i]), latent=self.latent[i].round(5).tolist())


@dataclass
class Lesson:
    kind: str
    group: str
    x: np.ndarray
    y: np.ndarray
    source: str
    scale: float = 1.

    def __post_init__(self):
        require(self.kind in KINDS and self.source and self.group, "Missing lesson identity")
        self.x = features(self.x)
        self.y = np.asarray(self.y, dtype="f")
        require(self.y.shape == (len(self.x),) and ((self.y >= 0) & (self.y <= 1)).all(),
                "Bad lesson outcomes")
        require(0 < self.scale <= 10, "Invalid weight")

    @property
    def size(self):
        return len(self.x)


class Mind:
    """One weight set. Query labels change the question, never the truth table."""
    def __init__(self, path=None, *, w=None):
        self.path = Path(path or MODELS / "common.npz")
        if w is None:
            with np.load(self.path, allow_pickle=False) as f:
                self.w = {k: f[k] for k in f.files}
            self.identity = sha(self.path)
        else:
            self.w = w
            self.identity = key({k:key(v.tolist()) for k, v in w.items()})
        require(str(self.w["version"]) == VERSION and tuple(self.w["kinds"]) == KINDS,
                "Incompatible world encoding")
        require(self.w["mean"].shape == (WIDTH,) and self.w["first"].shape == (WIDTH, DEPTH),
                "Incompatible feature dimensions")
        require(all(np.isfinite(v).all() for v in self.w.values() if v.dtype.kind in "fi"),
                "Invalid model state")
        self.total_rows = 0

    def read(self, kind, observations, *, no_context=False):
        x = features(observations)
        self.total_rows += len(x)
        w = self.w
        v = np.clip((x - w["mean"]) * w["inverse"], -7., 7.)
        z = np.tanh(v @ w["first"] + w["questions"][KINDS.index(kind)] + w["offset"])
        mean = z.mean(0)
        high = z.max(0)
        if no_context:
            mean = np.zeros_like(mean)
            high = np.zeros_like(high)
        # One round of parallel messages through the common situation node.
        local = z @ w["self"] + (z * mean) @ w["interact"]
        summary = mean @ w["average"] + high @ w["maximum"]
        h = np.tanh(local + summary + w["bias"]) + z
        encoded = np.tanh(h @ w["refine"] + w["shift"])
        score = encoded @ w["out"] + w["prior"]
        return Reading(sigmoid(score), encoded, score)

    def save(self, path):
        pack(path, **self.w)


class EpisodicView:
    """Cross-reference earlier outcomes without converting a memory into evidence."""
    def __init__(self, records=()):
        self.records = tuple(records)

    def neighbors(self, state, model, take=3):
        records = [r for r in self.records if r.get("model") == model and len(r.get("latent", ())) == DEPTH]
        if not records:
            return []
        distances = normalized(np.asarray([r["latent"] for r in records])) @ normalized(np.asarray(state))
        return [dict(source=records[i]["source"], similarity=round(float(distances[i]), 6),
                     outcome=records[i].get("outcome"), use="suggestion")
                for i in np.argsort(-distances, kind="stable")[:take]]

    @staticmethod
    def update(old, record, max_recent=80):
        # The older history remains reachable in its exact checkpoint.
        return (list(old or []) + [record])[-max_recent:]
