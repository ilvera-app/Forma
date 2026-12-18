"""Propose edits learned from human changes. The observer remains an independent component."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from . import change
from .distribution import Preference
from .paths import MODELS,read,sha,key,require

EXTENDED=("changes","changes_trace","former_trace","simple_trace","uniform")


@lru_cache(maxsize=1)
def model():
    data=read(MODELS/"intervention.json")
    parameters=Preference(MODELS/"intervention.npz")
    require(parameters.identity==data["weights"]and data["basis"]==sha(MODELS/"natural.json"),
            "Unbound edit weighting")
    return parameters


def identity():
    learned=model()
    knowledge,source=change.experience()
    return key([learned.identity,source.identity,sha(MODELS/"grammar.json"),sha(MODELS/"denoise.npz")])


@dataclass
class Extended:
    change:float
    previous:float

    def rank(self,method,trace,cost):
        if method=="simple_trace":return 2.6*trace-cost
        if method=="former_trace":return 2.6*trace+self.previous
        return self.change + (2.6*trace if method in ("changes_trace","full")else 0.)


def rank(program,original):
    data,_=change.experience()
    basis,marks=data.add(program)
    choices=program.actions
    if not choices:return basis,[],[]
    x,early=data.read(program,choices,original,marks)
    # Normalize scores per problem before any measurements. The coefficient on observed
    # trace coverage stays identical to the earlier search. It is not a probability.
    values=change.scale(model().read(x))
    past=change.earlier(np.asarray([a.cost for a in choices]),early.logits)
    result=[Extended(float(a),float(b))for a,b in zip(values,past,strict=True)]
    return basis,result,early
