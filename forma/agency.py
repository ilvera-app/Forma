"""Functional affect and self-knowledge. No signal is an observation of correctness."""
from __future__ import annotations
from dataclasses import dataclass
import math
import numpy as np

from .paths import key, require

TENDENCIES=dict(curiosity=.62,doubt=.43,surprise=.12,concern=.36,frustration=.08,
                familiarity=.14,delight=.14,satisfaction=.19,drive=.57)
DECAY=dict(curiosity=.57,doubt=.32,surprise=.16,concern=.63,frustration=.76,
           familiarity=.69,delight=.45,satisfaction=.66,drive=.61)


def bounded(x):
    return min(1.,max(0.,float(x)))


def entropy(p):
    p=bounded(p)
    return 0. if p in (0.,1.) else -(p*math.log2(p)+(1-p)*math.log2(1-p))


@dataclass(frozen=True)
class Experience:
    novelty:float
    conflict:float
    uncertainty:float
    impact:float
    estimate:float
    measured:float|None
    preference:float|None=None
    obstruction:float=0.
    chance_to_learn:float=.5

    def response(self):
        known=self.measured is not None
        success=bounded(self.measured)if known else 0
        residual=abs(success-self.estimate)if known else 0.
        fulfilled=(success*(.5+.5*bounded(self.preference)) if self.preference is not None else success)
        fresh=self.novelty
        confusion=1-(1-self.conflict)*(1-self.uncertainty)
        felt=dict(curiosity=self.chance_to_learn*(.38+.32*fresh+.30*confusion)+.22*residual,
              doubt=confusion, surprise=residual, concern=self.impact*(.32+.68*confusion),
              frustration=self.obstruction*(1.-success*.75),
              familiarity=(1.-fresh)*(1.-residual),
              delight=fulfilled*(fresh+max(0.,success-self.estimate)) if self.preference is not None else 0.,
              satisfaction=fulfilled, drive=self.chance_to_learn*(.25+.5*residual+.35*self.obstruction+.25*confusion))
        return {k:bounded(v) for k,v in felt.items()}


class Character:
    """An individual prior, revisions from past experience, and a decaying present state."""
    def __init__(self,memory=None,muted=()):
        old=memory or {}
        self.values=dict(old.get("values",TENDENCIES))
        self.disposition=dict(old.get("disposition",TENDENCIES))
        self.steps=old.get("steps",0)
        self.muted=set(muted)
        require(set(self.values)==set(self.disposition)==set(TENDENCIES)and self.muted<=set(TENDENCIES)
                and all(0<=v<=1 for v in [*self.values.values(),*self.disposition.values()]),"Invalid state")

    def __getitem__(self,name):
        return 0. if name in self.muted else self.values[name]

    def feel(self,event):
        felt=event.response()
        before=self.values.copy()
        for k,signal in felt.items():
            w=DECAY[k]
            self.values[k]=bounded(w*before[k]+(1-w)*(.18*self.disposition[k]+.82*signal))
            # The prior moves slowly, and the bounds remain fixed.
            self.disposition[k]=.985*self.disposition[k]+.015*self.values[k]
        self.steps+=1
        return dict(inputs=event.__dict__,before=before,after=self.values.copy(),step=self.steps)

    def memory(self):
        return dict(values=self.values.copy(),disposition=self.disposition.copy(),steps=self.steps)

    def control(self,*,maximum=300):
        """Soft tradeoffs. Explicit requests, total budget and truth requirements are invariant."""
        exploration=bounded(.15+.45*self["curiosity"]+.32*self["frustration"]+
                            .22*self["familiarity"]-.18*self["satisfaction"])
        checks=bounded(.15+.40*self["concern"]+.34*self["doubt"]+.22*self["surprise"])
        innovation=bounded(.09+.45*self["delight"]+.25*self["familiarity"]+
                            .35*self["curiosity"]-.32*self["concern"])
        effort=bounded(.50+.24*self["drive"]+.18*self["doubt"]+.18*self["surprise"]-.16*self["satisfaction"])
        return dict(exploration=exploration,attention=3+int(checks*7),verify=checks,
                    attempts=min(maximum,max(1,round(maximum*effort))),innovation=innovation,
                    reflection=bounded(.5*self["drive"]+.3*self["surprise"]+.2*self["frustration"]),
                    patience=bounded((1-self["frustration"])*.5+.5*self["satisfaction"]))

    def intentions(self,pending):
        weights=self.control()
        priorities=[]
        for row in pending:
            priority=(row["impact"]*weights["verify"]+row["uncertainty"]*(.15+weights["exploration"])
                      +row.get("surprise",0)*weights["reflection"])/max(1.,row["cost"])**.5
            priorities.append(dict(row,priority=priority))
        return sorted(priorities,key=lambda r:(-r["priority"],r["id"]))


def calibrate(old,question,forecast,measurement):
    """Retain a reliability diary for a precisely named forecast and observed outcome."""
    result=dict(old or {})
    prior=result.get(question,dict(n=0,brier=0.,success=0,bias=0.))
    if measurement is not None:
        p=bounded(forecast)
        y=int(bool(measurement))
        n=prior["n"]+1
        result[question]=dict(n=n,brier=prior["brier"]+((p-y)**2-prior["brier"])/n,
            success=prior["success"]+y,bias=prior["bias"]+(p-y-prior["bias"])/n)
    return result


def self_estimate(diary,question,prior=.5):
    r=(diary or {}).get(question,{})
    n=r.get("n",0)
    return dict(observed=n,prior=prior,estimated=(2*prior+r.get("success",0))/(n+2),
                previous_error=r.get("brier"),exposure="local measurements only")


def goal(what,why,parent,uncertainty,impact=1.,cost=1.,surprise=0.):
    return dict(id=key([what,why,parent]),question=what,reason=why,source=parent,impact=bounded(impact),
                uncertainty=bounded(uncertainty),cost=cost,surprise=bounded(surprise),permission=None)
