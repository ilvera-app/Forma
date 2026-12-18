"""Verify hidden finite dynamics with a state cover, a transition cover and separating futures."""
from .behavior_index import Index,advance,access,signatures
from .paths import require
import numpy as np
import random,time


def witnesses(t,output):
    # Grow a characterizing set. If refinement stops early, the candidate cannot
    # supply as many distinguishable states as the given upper bound.
    n=len(t)
    samples=[((),tuple(output))]
    labels=list(output)
    while len(set(labels))<n:
        best=len(set(labels))
        record=None
        for suffix,obs in samples:
            for a in range(len(t[0])):
                column=tuple(obs[row[a]]for row in t)
                new=list(zip(labels,column))
                count=len(set(new))
                if count>best:
                    best=count
                    record=(a,)+suffix,column,new
        if not record:return None
        suffix,column,labels=record
        samples.append((suffix,column))
    return [s for s,_ in samples]


def cover(t,suite):
    representatives=access(t)
    bases=dict.fromkeys(list(representatives.values())+[x+(a,) for x in representatives.values()
               for a in range(len(t[0]))])
    return list(dict.fromkeys(x+suffix for x in bases for suffix in suite))


def probe_plan(archive,prefix,suffix,seed,method):
    rng=random.Random(seed)
    candidates=[list(x)for x in suffix]
    if method=="fixed":return candidates[:10]
    # Choose continuations that distinguish pairs of states on simulated, previously
    # unseen sensor readouts of training machines. No task outcomes participate.
    sample=np.array(rng.sample(archive,384))
    randoms=np.random.default_rng(seed)
    labels=randoms.integers(0,2,size=sample.shape[:2])
    a,b=np.triu_indices(sample.shape[1],1)
    rows=np.arange(len(sample))[:,None]
    obs=[]
    for x in candidates:
        q=np.broadcast_to(np.arange(sample.shape[1]),sample.shape[:2])
        for j in x:q=sample[rows,q,j]
        y=labels[rows,q]
        obs.append(y[:,a]!=y[:,b])
    unresolved=np.ones_like(obs[0],dtype=bool)
    result=[]
    while len(result)<10:
        idx=0 if not result else max(range(len(candidates)),key=lambda i:np.count_nonzero(unresolved&obs[i]))
        result.append(candidates.pop(idx))
        unresolved&=~obs.pop(idx)
    return result


class Certified(Index):
    def __init__(self,archive,prefix,suffix,mode,budget=128):
        start=time.perf_counter_ns()
        tests=probe_plan(archive,prefix,suffix,372891,mode)
        super().__init__(archive,prefix,tests,"random" if mode=="fixed" else mode,budget)
        if mode=="scan":
            # Use a packed collision filter instead of a Python walk over procedures.
            self.i,self.j=np.triu_indices(len(prefix),1)
            same=self.reps[:,self.i]==self.reps[:,self.j]
            self.packed=np.ascontiguousarray(np.packbits(same,axis=1))
        self.stats=dict(build=time.perf_counter_ns()-start,projections=self.catalog,
                      size=len(archive),suffix=tests)

    def search(self,signals):
        if self.mode!="scan":return super().search(signals)
        x=np.array(signals,dtype=np.uint32)
        mask=np.packbits(x[self.i]!=x[self.j])
        return np.flatnonzero(~(self.packed&mask).any(axis=1)).tolist(),len(self.archive),len(self.archive)

    def answer(self,labels,ask):
        started=time.perf_counter_ns()
        k=len(self.suffix)
        raw={tuple(x+z):labels[j*k+i]for j,x in enumerate(self.prefix)for i,z in enumerate(self.suffix)}
        remaining=512-len(raw)
        events=[]
        def update(paths):
            nonlocal remaining
            missing=[x for x in dict.fromkeys(paths) if x not in raw]
            if len(missing)>remaining:return False
            if missing:
                values=ask(missing)
                require(len(values)==len(missing),"Response count")
                raw.update(zip(missing,values))
                events.extend(zip(missing,values))
                remaining-=len(missing)
            return True
        signals=[sum(y<<(3*i) for i,y in enumerate(labels[j:j+k]))for j in range(0,len(labels),k)]
        order,touched,visited=self.search(signals)
        chosen=verified=None
        attempts=0
        for i in order:
            attempts+=1
            t=self.archive[i]
            out=[None]*len(t)
            good=True
            for x,y in raw.items():
                q=advance(t,x)
                if out[q] is not None and out[q]!=y:
                    good=False
                    break
                out[q]=y
            if not good:continue
            if None in out:
                reps=access(t)
                if not update([reps[q]for q,y in enumerate(out)if y is None]):continue
                out=[raw[reps[q]] if y is None else y for q,y in enumerate(out)]
            probes=witnesses(t,out)
            if not probes:continue
            suite=cover(t,probes)
            if not update(suite):continue
            if all(out[advance(t,x)]==y for x,y in raw.items()):
                chosen=i
                verified=out
                break
        return dict(index=chosen,output=verified,touched=touched,visited=visited,verified=attempts,
                    probes=events,observations=len(raw),ns=time.perf_counter_ns()-started)
