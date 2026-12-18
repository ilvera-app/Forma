"""Persist the executable procedure portfolio, without prior observations, labels or oracle state."""
from collections import OrderedDict
from pathlib import Path
import numpy as np
from .procedure_portfolio import Portfolio
from .paths import key,canonical,require,atomic,read


def tuples(x):
    return tuple(map(tuples,x)) if isinstance(x,list) else x


class PersistentLearner(Portfolio):
    def __init__(self):
        super().__init__("learned")

    def snapshot(self):
        p=self.pred
        a=self.activations
        return dict(version=1,tick=self.tick,evictions=self.evictions,rows=list(self.rows.items()),
            programs=list(self.programs.items()),history=list(p.history.items()),clock=p.clock,
            covariance=p.cov.tolist(),rhs=p.rhs.tolist(),weights=p.w.tolist(),
            activations=list(a.counts.items()),losses=a.losses,mixture=a.weights)

    def save(self,path):
        blob=self.snapshot()
        atomic(Path(path),canonical(dict(state=blob,digest=key(blob))))

    @classmethod
    def load(cls,path):
        doc=read(path)
        v=doc["state"]
        require(key(v)==doc["digest"] and v["version"]==1,"Damaged or incompatible snapshot")
        agent=cls()
        agent.rows=OrderedDict(tuples(v["rows"]))
        agent.programs=dict(tuples(v["programs"]))
        require(len(agent.rows)<=agent.cap and len(agent.programs)<=3 and
                all(key(t)==k for k,t in agent.rows.items()),"Invalid memory")
        agent.tick=v["tick"]
        agent.evictions=v["evictions"]
        p=agent.pred
        p.history=OrderedDict(tuples(v["history"]))
        p.clock=v["clock"]
        p.cov=np.asarray(v["covariance"])
        p.rhs=np.asarray(v["rhs"])
        p.w=np.asarray(v["weights"])
        a=agent.activations
        a.counts=OrderedDict(v["activations"])
        a.losses=v["losses"]
        a.weights=v["mixture"]
        require(canonical(agent.snapshot())==canonical(v),"Snapshot did not round-trip")
        return agent
