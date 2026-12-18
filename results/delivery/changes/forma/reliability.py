"""Learn and challenge relations among forecasts without changing evidence, ranks or permissions."""
from __future__ import annotations

from dataclasses import dataclass
import math
import numpy as np

from .paths import key,require


@dataclass(frozen=True)
class Relation:
    minimum:bool=False
    maximum:bool=False

    def accepts(self,total):
        return bool((not self.minimum or total>=1-1.e-7)and (not self.maximum or total<=1+1.e-7))

    @property
    def label(self):
        return ("one"if self.minimum and self.maximum else "at least one" if self.minimum else
                "at most one"if self.maximum else "open")

    def read(self,scores):
        p=np.asarray(scores,dtype="d")
        require(p.ndim==1 and p.size and np.isfinite(p).all() and p.min()>=0 and p.max()<=1,"Invalid forecasts")
        total=float(p.sum())
        if self.accepts(total):return p.copy()
        if total<1: # Equal uplift suffices. No component can exceed one.
            out=p+(1-total)/len(p)
        else:
            sorted_p=np.sort(p)[::-1]
            mean=(np.cumsum(sorted_p)-1)/np.arange(1,len(p)+1)
            position=np.nonzero(sorted_p>mean)[0][-1]
            out=np.maximum(0.,p-mean[position])
        require(self.accepts(out.sum())and out.min()>=-1.e-9 and out.max()<=1+1.e-9,"Invalid adjustment")
        return np.clip(out,0.,1.)


class Notebook:
    """Reversible state. Only observations bearing a distinct group identity can expand support."""
    def __init__(self,rows=(),support=12):
        self.support=support
        self.entries={}
        self.groups=set()
        self.required=self.exclusive=True
        for record in rows:self.ingest(**record)

    def ingest(self,*,identity,group,total,size,origin):
        require(type(size)is int and size>0 and math.isfinite(total)and 0<=total<=size and
                isinstance(group,str)and group and origin in ("observed","fit"),"No direct observation")
        require(identity not in self.entries,"Repeated event")
        before=self.current()
        self.required &= bool(total>=1-1.e-7)
        self.exclusive &= bool(total<=1+1.e-7)
        self.groups.add(group)
        self.entries[identity]=dict(identity=identity,group=group,total=total,size=size,origin=origin)
        return dict(previous=before.label,refuted=not before.accepts(total),now=self.current().label,permission=None)

    def current(self):
        return Relation(self.required,self.exclusive)if len(self.groups)>=self.support else Relation()

    def checkpoint(self):
        content=dict(rows=list(self.entries.values()),support=self.support)
        return dict(**content,signature=key(content))

    @classmethod
    def reopen(cls,record):
        values=dict(rows=record["rows"],support=record["support"])
        require(record["signature"]==key(values),"Question history changed")
        return cls(**values)


def describe(p):
    p=np.asarray(p,dtype="d")
    n=math.log(len(p))
    total=float(p.sum())
    best=np.partition(p,-2)[-2:]if len(p)>1 else np.array([0,p[0]])
    return np.array([n,np.log1p(total),p.max(),abs(best[1]-best[0]),np.mean(4*p*(1-p)),p.std(),
            np.log1p(abs(total-1)),float(abs(total-1)<.25)],dtype="d")


def transfer(features,available):
    """The similar question is inferred from its population of scores alone."""
    labels=list(available)
    X=np.stack([a for a in features.values()])
    spread=np.maximum(X.std(0),.08)
    def distance(label):
        return float(np.mean(((features[label]-features["query"])/spread)**2))
    nearby=sorted(labels,key=lambda k:(distance(k),k))[:3]
    prediction=Relation(sum(available[k].minimum for k in nearby)>=2,
                        sum(available[k].maximum for k in nearby)>=2)
    return prediction,[(k,round(distance(k),5))for k in nearby]
