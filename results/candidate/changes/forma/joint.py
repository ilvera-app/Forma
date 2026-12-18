"""A common learnable view, with local translations for different kinds of evidence.

One artifact contains all dimensions. The isolated control uses one copy of
the update per question. Downstream reasoning always receives the same shape.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
import math
import numpy as np

from .mind import KINDS,WIDTH,DEPTH,Reading,features,sigmoid,pack
from .paths import MODELS,read,sha,key,require

QUESTIONS=(*KINDS,"site","amend","follow","survive")
UNIT="view.2"
LOCAL=("sensory","offset")
CROSS=("self","context","average","peak","relevance","attended","shift","refine","final","answer","prior")


def translated(q):
    return str(QUESTIONS.index(q))+"."


class Joint:
    def __init__(self,path=None,weights=None):
        if weights is None:
            self.path=Path(path or MODELS/"whole.npz")
            with np.load(self.path,allow_pickle=False)as data:
                weights={k:data[k]for k in data.files}
            self.identity=sha(self.path)
        else:
            self.identity=key([v.shape for v in weights.values()])
        self.w=weights
        require(str(weights["version"])==UNIT and tuple(weights["questions"])==QUESTIONS,
                "Incompatible concepts")
        self.mode=str(weights["mode"])
        require(self.mode in ("shared","separate","alone","coupled"),"Unknown comparison")
        require(all(np.isfinite(v).all()for v in self.w.values()if v.dtype.kind in "df"),"Nonfinite coefficients")
        self.maps={}
        for q in QUESTIONS:
            tags=translated(q)
            prefix=tags if self.mode=="separate"else "global."
            self.maps[q]={**{k:weights[tags+k] for k in [*LOCAL,"mean","inverse"]},
                           **{k:weights[prefix+k]for k in CROSS}}
        self.total_rows=0

    def save(self,path):
        pack(path,**self.w)

    def branch(self,question):
        return Channel(self,question)

    def read(self,kind,observations,*,no_context=False):
        a=self.maps[kind]
        x=features(observations)
        self.total_rows+=len(x)
        x=((x-a["mean"])*a["inverse"]).clip(-6,6)
        z=np.tanh(x@a["sensory"]+a["offset"])
        if no_context or self.mode=="alone":
            mean=peak=pooled=np.zeros_like(z[0])
        else:
            mean=z.mean(0)
            peak=z.max(0)
            angles=z@a["relevance"]
            mass=np.exp(angles-angles.max())
            pooled=(mass/mass.sum())@z
        base=z@a["self"]+(z*mean)@a["context"]
        combined=mean@a["average"]+peak@a["peak"]+pooled@a["attended"]
        y=np.tanh(base+combined+a["shift"])+z
        latent=np.tanh(y@a["refine"]+a["final"])
        logits=latent@a["answer"]+a["prior"]
        return Reading(sigmoid(logits),latent,logits)


@dataclass
class Channel:
    model:Joint
    question:str

    @property
    def identity(self):
        return self.model.identity

    def read(self,kind,observations,*,no_context=False):
        return self.model.read(self.question,observations,no_context=no_context)
