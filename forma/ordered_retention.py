"""Retain ordered dynamics. Induce variable-size programs by aligning measured state trajectories."""
from itertools import groupby
from collections import OrderedDict,deque
from functools import lru_cache
import random,time
from . import dynamics as d,split_memory as sm,coordinates
from .retention import Predictor,minimize
from .paths import key,require


def orderings(t):
    for j in range(len(t[0])):
        path=[0]
        seen={0}
        while t[path[-1]][j] not in seen:
            path.append(t[path[-1]][j])
            seen.add(path[-1])
        if len(path)==len(t):
            inv={q:i for i,q in enumerate(path)}
            yield j,tuple(tuple(inv[x]for x in t[q]) for q in path)


def runs(t):
    # Store successive differences. No particular action or sensor is special.
    result=[]
    for col in zip(*t):
        ds=[b-a for a,b in zip(col,col[1:])]
        result.append((col[0],tuple((v,len(list(g))) for v,g in groupby(ds))))
    return tuple(result)


def align(x,y,n,m):
    def line(a,b):
        slope,remainder=divmod(b-a,m-n)
        if remainder or abs(slope)>1:raise ValueError
        return slope,a-slope*n
    try:
        cols=[]
        for (u,a),(v,b) in zip(x,y,strict=True):
            if tuple(i for i,_ in a)!=tuple(i for i,_ in b):return None
            cols.append((line(u,v),tuple((p,line(i,j))for (p,i),(_,j) in zip(a,b))))
        return tuple(cols)
    except ValueError:return None


def render(template,n):
    cols=[]
    for (a,b),parts in template:
        col=[a*n+b]
        for step,(s,k) in parts:
            count=s*n+k
            if count<0 or count>n:return None
            for _ in range(count):col.append(col[-1]+step)
        if len(col)!=n or min(col)<0 or max(col)>=n:return None
        cols.append(col)
    t=tuple(zip(*cols))
    return t


def paths(t):
    reached={0:()}
    q=[0]
    for i in q:
        for a,v in enumerate(t[i]):
            if v not in reached:
                reached[v]=reached[i]+(a,)
                q.append(v)
    return tuple(reached[i] for i in range(len(t))) if len(t)==len(q) else None


def dest(t,x):
    q=0
    for j in x:q=t[q][j]
    return q


class Ordered:
    def __init__(self,mode,cap=6):
        self.mode=mode
        self.cap=cap
        self.rows=OrderedDict()
        self.pred=Predictor()
        self.programs={}
        self.catalog=None
        self.tick=0

    def remember(self,model,origin):
        self.tick+=1
        if self.mode=="scratch" or (self.mode=="frozen" and self.tick>6):return
        if not model:
            self.pred.observe(None)
            return
        t=minimize(dict(delta=model.transitions,output=model.output))
        k=key(t)
        self.pred.observe(k)
        if k in self.rows:
            self.rows.move_to_end(k)
            return
        self.rows[k]=t
        if self.mode not in ("lru","tables"):
            for z,r in self.rows.items():
                if len(r)==len(t):continue
                for a,u in orderings(r):
                    for b,v in orderings(t):
                        if a!=b:continue
                        candidate=align(runs(u),runs(v),len(u),len(v))
                        if candidate and render(candidate,len(u))==u and render(candidate,len(v))==v:
                            self.programs[candidate]=(z,k)
            while len(self.programs)>3:self.programs.pop(next(iter(self.programs)))
        if len(self.rows)>self.cap:
            victim=next(iter(self.rows)) if self.mode in ("fifo","lru") else min(self.rows,key=self.pred.estimate)
            del self.rows[victim]
        self.catalog=None

    def compile(self):
        if self.catalog is None:
            ts={t:"reuse" for t in self.rows.values()}
            for template in self.programs:
                for n in range(3,41):
                    t=render(template,n)
                    if t:ts.setdefault(t,"generated")
            self.catalog=[]
            for t,route in sorted(ts.items(),key=lambda x:len(x[0])):
                access=paths(t)
                if access:self.catalog.append((t,route,access))
        return self.catalog

    def answer(self,observe,seed,budget=384,actions=2000):
        start=time.perf_counter_ns()
        def checked(x):
            if raw.events+len(x)>actions:raise coordinates.StopActions
            return observe(x)
        raw=d.Instrument(4,checked,"anonymous",budget)
        rng=random.Random(seed)
        tree=sm.Tree(raw)
        model=None
        route="scratch"
        rejected=0
        try:
            candidates=self.compile()
            if candidates:
                for a in range(4):
                    for k in (1,3,7,16,40):raw((a,)*k)
                # Learn fresh outputs on access histories. Test predicted equivalences on non-tree edges.
                for t,method,access in candidates:
                    if raw.events>actions*.55:break
                    labels={}
                    def bind(x,y):
                        q=dest(t,x)
                        return labels.setdefault(q,y)==y
                    if not all(bind(x,y) for x,y in raw.responses.items()):continue
                    boundaries=[]
                    for a in range(4):
                        orbit=set()
                        i=0
                        while i not in orbit:
                            orbit.add(i)
                            i=t[i][a]
                        boundaries.extend([(a,)*(len(orbit)-1),(a,)*len(orbit)])
                    if any(not bind(x,raw(x)) for x in boundaries):continue
                    frontier=[x+(a,)for i,x in enumerate(access) for a in range(4) if x+(a,)!=access[t[i][a]]]
                    rng.shuffle(frontier)
                    loops=[x+(a,)*k for i,x in enumerate(access) for a in range(4)
                           if t[i][a]==i for k in (1,3)]
                    probes=loops[:12]+sorted(frontier[:10],key=len)+list(access)+frontier[10:22]
                    if any(not bind(x,raw(x)) for x in probes):
                        rejected+=1
                        continue
                    proposed=d.Dynamics(tuple(labels[i] for i in range(len(t))),t)
                    # Reject an attractive shortcut on a held-back set of longer self-generated probes.
                    if any(proposed.forecast(x)!=raw(x) for x in
                           (tuple(rng.choices(range(4),k=rng.randint(9,24)))for _ in range(18))):
                        rejected+=1
                        continue
                    model=proposed
                    route=method
                    break
            if not model:tree.investigate(seed,"contrast")
        except (d.Exhausted,coordinates.StopActions):pass
        if not model:model=tree.model
        if model and any(model.forecast(x)!=y for x,y in raw.responses.items()):model=None
        self.remember(model,route)
        return dict(code=dict(delta=model.transitions,output=model.output) if model else None,
                    route=route,probes=raw.cost,steps=raw.events,rejected=rejected,entries=list(self.rows),
                    programs=len(self.programs),ns=time.perf_counter_ns()-start)
