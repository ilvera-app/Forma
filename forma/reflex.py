"""Lossless specialization for repeat planning on a frozen deterministic world.
Precompute shortest witnesses, never the answers to future requests. General contracts use policy().
"""
from itertools import product
from . import dynamics as d
from .paths import key,require


def _result(model,states,terms,allowed,limit,path,visited):
    tree=None
    if path is not None:
        q=states[0]
        steps=[]
        for a in path:
            q=model.transitions[q][a]
            steps.append((a,str(model.output[q])))
        tree=dict(stop=True,cost=0)
        for a,symbol in reversed(steps):
            tree=dict(stop=False,cost=1+tree["cost"],action=a,after={symbol:tree})
    return dict(plan=tree,visited=visited,scope=dict(allowed=allowed,maximum_steps=limit,model=model.identity,
              requirements=[v.report() for v in terms],invariants=[]),states=states,
              unresolved=None if tree else "No robust plan found within budget",
              principal="all listed possible histories",permission=None)


def _paths(model,start):
    """Breadth-first order is length then first action order. Repeated states cannot improve either."""
    queue=[(start,())]
    seen={start}
    for q,path in queue:
        yield q,path
        for a,r in enumerate(model.transitions[q]):
            if r not in seen:
                queue.append((r,path+(a,)))
                seen.add(r)


def simple(model,starts,requirements,allowed,*,throughout=(),limit=5,max_work=12000):
    """Matched fast-path reference without compilation."""
    allowed=tuple(allowed)
    if not _supported(model,starts,allowed,throughout,limit,max_work):
        return d.policy(model,starts,requirements,allowed,throughout=throughout,limit=limit,max_work=max_work)
    require(requirements,"No requirements")
    for term in requirements:d.word(term.test,model.width)
    start=model.advance(d.word(starts[0],model.width))
    visits=0
    best=None
    for q,path in _paths(model,start):
        if len(path)>limit:break
        visits+=1
        if all(t.test_on(model,q) for t in requirements):
            best=path
            break
    return _result(model,(start,),requirements,allowed,limit,best,visits)


def _supported(model,starts,allowed,throughout,limit,work):
    # For single-digit symbol/action IDs every equal-depth single-branch tree has equal wire length.
    # Require a full work allowance for the original search before skipping it.
    return (len(starts)==1 and not throughout and 0<=limit<=16 and 0<work<=100000 and
            len(model)*(limit+1)<=work and model.width<=10 and max(model.output)<10 and
            allowed==tuple(range(model.width)) and all(type(a) is int for a in allowed))


class Index:
    """Immutable model binding. A scoped application must also check revision and active evidence."""
    def __init__(self,model):
        self.model=model
        self.orders=tuple(tuple(_paths(model,q)) for q in range(len(model)))
        self.mask=(1<<len(model))-1
        self.conditions={}
        for size in range(4):
            if model.width**size>128:break
            for test in product(range(model.width),repeat=size):
                by_output={}
                for q in range(len(model)):
                    y=model.forecast(test,q)
                    by_output[y]=by_output.get(y,0)|(1<<q)
                self.conditions[test]=by_output
        self.eligible=max(model.output)<10 and model.width<=10
        self.allowed=tuple(range(model.width))

    def policy(self,starts,requirements,allowed,*,throughout=(),limit=5,max_work=12000):
        m=self.model
        allowed=tuple(allowed)
        if not (self.eligible and len(starts)==1 and not throughout and allowed==self.allowed and
                all(type(a) is int for a in allowed) and 0<=limit<=16 and
                len(m)*(limit+1)<=max_work<=100000):
            return d.policy(m,starts,requirements,allowed,throughout=throughout,limit=limit,max_work=max_work)
        require(requirements,"No requirements")
        start=m.advance(d.word(starts[0],m.width))
        valid=self.mask
        for term in requirements:
            test=d.word(term.test,m.width)
            by_output=self.conditions.get(test)
            if by_output is None:
                return d.policy(m,starts,requirements,allowed,throughout=throughout,limit=limit,max_work=max_work)
            accepted=0
            for v in term.values:accepted|=by_output.get(v,0)
            valid &= accepted if term.desired else self.mask^accepted
        visits=0
        best=None
        if valid:
            for q,path in self.orders[start]:
                if len(path)>limit:break
                visits+=1
                if (valid>>q)&1:
                    best=path
                    break
        return _result(m,(start,),requirements,allowed,limit,best,visits)


class Recall:
    """An invalidated model is unusable, even with cached paths. Store a separate instance per source."""
    def __init__(self):self.current=None
    def bind(self,packet,source):
        require(source and packet["source"]==source and packet["digest"]==key({k:v for k,v in packet.items()
                  if k!="digest"}),"Changed or foreign memory")
        require(packet.get("model") and not packet.get("conflicts") and not packet.get("disputed"),
                "No consistent knowledge")
        graph=d.Dynamics.restore(packet["model"])
        require(all(graph.forecast(x)==y for x,y in packet["records"]),"Contradicted graph")
        self.current=(source,packet["digest"],Index(graph))

    def get(self,source,commitment):
        require(self.current and self.current[:2]==(source,commitment),"Stale evidence")
        return self.current[2]

    def revoke(self):self.current=None
