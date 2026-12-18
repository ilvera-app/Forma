"""Common uncertainty calculus for choosing an observation of a competing explanation.

The hypotheses need not include the truth. Measurements condition their
relative mass, never convert one into a proof. Missing predictions survive
a hard observation without ever receiving credit for a correct answer.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
import numpy as np

from .paths import key,require


def simplex(w):
    x=np.array(w,dtype="d",copy=True)
    require(len(x)>0 and x.ndim==1 and np.isfinite(x).all() and (x>=0).all() and float(x.sum())>0,
            "Missing hypotheses")
    return x/x.sum()


def expected_ambiguity(probabilities,prior):
    """Information in noisy replies. A deterministic prediction is a point mass."""
    p=np.asarray(probabilities,dtype="d")
    weights=simplex(prior)
    require(p.ndim==3 and p.shape[1]==len(weights) and np.isfinite(p).all()
            and (p>=0).all()and np.allclose(p.sum(-1),1.),"Invalid reply law")
    marginal=np.einsum("ahk,h->ak",p,weights)
    def entropy(q):
        return -(q*np.log2(q.clip(min=1e-300))).sum(-1)
    return np.maximum(0.,entropy(marginal)-entropy(p)@weights)


def revise(prior,probability,*,smoothing=0.):
    w=simplex(prior)
    v=np.asarray(probability,dtype="d")
    require(v.shape==w.shape and (v>=0).all()and (v<=1).all() and 0<=smoothing<1,"Invalid observation")
    evidence=float(w@v)
    if evidence==0.:
        return None,0.
    adjusted=w*v/evidence
    return (1.-smoothing)*adjusted+smoothing*w,evidence


class Contrast:
    """Group indistinguishable future observations without losing their individual identities."""
    def __init__(self,table,mass=None):
        require(bool(table) and len(table[0])>0,"Empty inquiry")
        n=len(table[0])
        require(all(len(row)==n for row in table),"Missing predictions")
        self.table=tuple(tuple(v for v in row)for row in table)
        self.mass=simplex(np.ones(n)if mass is None else mass)
        require(len(self.mass)==n,"Unknown explanations")
        self.groups=[]
        self.visible=set()
        self.conflict=False
        self.experiences=[]
        for row in self.table:
            groups={}
            for i,v in enumerate(row):
                if v is not None:
                    groups.setdefault(key(v),[]).append(i)
            self.groups.append(groups)
        self.codes=[]
        for row in self.table:
            self.codes.append(tuple(key(v) if v is not None else None for v in row))

    def values(self):
        estimates=[]
        for i,row in enumerate(self.groups):
            counts=np.array([self.mass[idx].sum()for idx in row.values()])
            reliable=counts.sum()
            gain=max(0.,reliable**2-float(counts@counts))
            if self.conflict or i in self.visible:
                gain=0.
            estimates.append((gain,reliable))
        return np.array(estimates)

    def choose(self,cost=None,mode="contrast",rng=None,noise=0.):
        if self.conflict:
            return None
        estimates=self.values()
        costs=np.ones(len(estimates))if cost is None else np.asarray(cost,dtype="d")
        require(costs.shape==(len(estimates),)and np.isfinite(costs).all()and np.all(costs>0),"Check cost")
        eligible=[i for i in range(len(self.table))if i not in self.visible]
        if not eligible:
            return None
        if mode=="random":
            return int(rng.choice(eligible))
        if mode=="ordered":
            return eligible[0]
        weights=estimates[:,0]/costs
        if weights.max()<1.e-10:
            return None
        if noise and rng is not None:
            weights*=1+float(noise)*rng.random(len(weights))
        return int(np.argmax(weights))

    def observe(self,index,y,provenance):
        require(not self.conflict and index not in self.visible and 0<=index<len(self.table)
                and isinstance(provenance,str)and provenance,"Stale or unowned observation")
        require(y is not None,"Missing outcome")
        self.visible.add(index)
        claim=key(y)
        codes=self.codes[index]
        # Unknown projections stay unresolved. They supply no likelihood advantage.
        ok=np.array([x==claim for x in codes])
        unknown=np.array([x is None for x in codes])
        evidence=float(self.mass@ok)
        weights=np.where(ok,1.,np.where(unknown,max(1.e-5,evidence),0.))
        post,p=revise(self.mass,weights)
        self.conflict=post is None
        if not self.conflict:
            self.mass=post
        self.experiences.append(dict(index=index,observed=claim,source=provenance,accounted=evidence,
               unresolved=int(unknown.sum()),survivors=0 if self.conflict else int((self.mass>0).sum()),
               outside=self.conflict))

    def result(self):
        good=[j for j in np.argsort(-self.mass)if self.mass[j]>0 and
              all(self.codes[i][j]is not None for i in self.visible)]
        return dict(remaining=[]if self.conflict else list(map(int,good)),outside=self.conflict,
                    measured=self.experiences.copy(),permission=None,general="unknown")
