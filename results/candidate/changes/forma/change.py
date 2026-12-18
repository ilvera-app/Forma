"""The offline, experience-based proposal distribution. It cannot grant an edit."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from .natural import Experience
from .paths import MODELS,read,sha,require,key
from .mind import Mind


@lru_cache(maxsize=1)
def experience():
    state=read(MODELS/"natural.json")
    file=MODELS/"grammar.json"
    require(sha(file)==state["grammar"] and sha(MODELS/"denoise.npz")==state["other"],"Unexpected basis")
    data=Experience(read(file))
    student=Mind(MODELS/"natural.npz")
    require(student.identity==state["weights"],"Unexpected model")
    return data,student


def scale(logits):
    a=float(np.median(logits))
    b=max(1.,float(np.percentile(abs(logits-a),75)))
    return np.clip((logits-a)/b,-4.,4.)


def earlier(cost,logits):
    return 1.15*scale(logits)-.66*cost


@dataclass
class Estimation:
    teacher:object
    first:object
    raw:np.ndarray
    support:np.ndarray
    cost:np.ndarray

    def scores(self):
        return dict(natural=self.first.logits,affinity=scale(self.first.logits)-.20*self.cost,
                    joint=scale(self.first.logits)+.40*earlier(self.cost,self.teacher.logits),
                    old_extended=earlier(self.cost,self.teacher.logits),
                    counts=self.support,shortest=-self.cost)


def estimate(program,options,marks,prior):
    data,student=experience()
    x,early=data.read(program,options,prior,marks)
    first=student.read("repair",x)
    # A control using empirical counts alone. The extra support is determined in fit.
    scores=x[:,63]+.4*x[:,67]+.4*x[:,68]+.3*x[:,69]+.2*x[:,89]
    return Estimation(early,first,x,scores,np.asarray([a.cost for a in options],dtype="f"))
