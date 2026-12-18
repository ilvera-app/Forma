"""Choose an experiment on an incomplete world. Observations and guesses stay separate."""
from __future__ import annotations

from dataclasses import dataclass
import math
import numpy as np
from .paths import WHOLE, read, require, sha
from .mind import Lesson, sigmoid

SOURCE=WHOLE/"diagnosis"


def archive(group):
    doc=read(SOURCE/f"observations-{group}.json")
    require(doc["upstream"]==sha(SOURCE/f"source-{group}.json"),"Changed evidence source")
    return doc["data"]


def matrix(group,revision,truth=False):
    meta=archive(group)[revision]
    folder="reserved" if truth else "public"
    path=SOURCE/f"raw/{folder}/{revision}.npy"
    require(sha(path)==meta["reference" if truth else "observations"], "Broken test receipt")
    data=np.load(path,allow_pickle=False)
    if truth:
        return data
    return np.unpackbits(data,axis=1,count=meta["columns"])


class Hypotheses:
    """Rows are observations we could seek. Columns are possible worlds.

    An all-zero reference world is present. The catalog need not include the
    true explanation. Surviving explanations guide attention only.
    """
    def __init__(self,x):
        require(x.ndim==2 and len(x)>0 and x.shape[1]>0 and ((x==0)|(x==1)).all(),
                "Invalid alternative worlds")
        self.raw=np.c_[x,np.zeros(len(x),dtype="uint8")]
        self.open=np.ones(self.raw.shape[1],dtype=bool)
        self.asked=[]
        self.remaining=np.ones(len(x),dtype=bool)
        self.density=self.raw.mean(1)
        self.breadth=self.raw.mean(0)
        self.level=self.raw@self.breadth
        self.spread=self.raw@(self.breadth**2)
        self.columns=self.raw.shape[1]

    def observe(self,row,value):
        require(type(value) in (bool,int) and value in (0,1) and 0<=row<len(self.raw)
                and self.remaining[row],"Stale or missing observation")
        self.asked.append((row,int(value)))
        self.open &= self.raw[row]==value
        self.remaining[row]=False

    def features(self):
        surviving=self.raw[:,self.open] if not self.open.all() else self.raw
        prior=self.density
        total=surviving.shape[1]
        q=surviving.mean(1) if total else prior
        n=self.columns
        batch=np.column_stack([prior,4*prior*(1-prior),np.log1p(prior*n),q,
            4*q*(1-q),np.log1p(q*total),q-prior,np.abs(q-prior),
            self.level/np.maximum(prior*n,1), self.spread/np.maximum(prior*n,1),
            np.full(len(q),total/n),np.full(len(q),math.log1p(n)),
            np.full(len(q),len(self.asked)),np.full(len(q),sum(y for _,y in self.asked)),
            np.minimum(q,1-q),np.log1p(np.minimum(q,1-q)*total),q==0.,q==1.])
        return batch.astype("f")

    def options(self,limit=96):
        f=self.features()
        ids=np.flatnonzero(self.remaining)
        if len(ids)>limit:
            ranked=[ids[np.argsort(-f[ids,j],kind="stable")] for j in (3,0,4,9)]
            ids=np.array(list(dict.fromkeys(i for row in zip(*ranked) for i in row))[:limit])
        return ids,f[ids]

    def next(self,brain,mode="shared",drive=.25,rng=None):
        ids,x=self.options()
        require(len(ids)>0, "Out of checks")
        if mode=="random":
            i=int((rng if rng is not None else np.random.default_rng(42)).integers(len(ids)))
            score=x[:,3]
        else:
            pred=brain.read("investigate",x,no_context=mode=="local")
            if mode=="prior":
                score=x[:,0]
            elif mode=="frequency":
                score=x[:,3]
            elif mode=="split":
                score=x[:,4]
            else:
                score=pred.p + float(drive)*x[:,4]*.20
            i=int(np.argmax(score))
        return int(ids[i]),float(score[i])

    def summary(self):
        return dict(hypotheses=self.columns,remaining=int(self.open.sum()),known=len(self.asked),
                    unmeasured=int(self.remaining.sum()),matches=self.asked,
                    unobserved_proven=0,coverage="recorded checks only",permission=None)


def lessons(group,split):
    require(group in ("Chart","Lang"),"Evaluation projects cannot teach")
    for revision in archive(group):
        x=matrix(group,revision)
        y=matrix(group,revision,True)
        worlds=Hypotheses(x)
        identity=group+"/"+revision
        for step in range(min(8,len(y))):
            ids,f=worlds.options()
            yield Lesson("investigate",identity,f,y[ids],f"{split}.observed/{revision}/{step}")
            worlds.observe(int(ids[np.argmax(f[:,4])]),int(y[ids[np.argmax(f[:,4])]]))
        # Simulated worlds are explicitly discounted and never counted as real test measurements.
        rng=np.random.default_rng(9091)
        for t in range(2):
            col=int(rng.integers(x.shape[1]))
            visible=np.delete(x,col,axis=1)
            world=Hypotheses(visible)
            for step in range(3):
                ids,f=world.options()
                yield Lesson("investigate",identity,f,x[ids,col],f"{split}.simulation/{revision}/{t}/{step}",.3)
                i=int(ids[np.argmax(f[:,3])])
                world.observe(i,int(x[i,col]))
