"""Persist newly inferred operators and their subalgebras without evaluation feedback."""
import time
from . import latent_algebra as a,translation_growth as ext
from .paths import key,require
from .growing_language import state,commutes


def paths(t):
    known={0:(0,0,0,0)}
    queue=[0]
    for q in queue:
        for i,v in enumerate(t[q]):
            if v not in known:
                known[v]=tuple(n+int(i==j) for j,n in enumerate(known[q]))
                queue.append(v)
    return known


def complete(code,ask):
    t=code['delta']
    out=list(code['output'])
    access=paths(t)
    for q,v in enumerate(out):
        if v is None:
            if not ask:return None
            y=ask(access[q])
            if y is None:return None
            out[q]=y
    return dict(delta=t,output=tuple(out))


class Session:
    def __init__(self,memory):
        self.atoms={tuple(map(tuple,t)) for t in memory}
        self.learned={}
        self.bank=None
        self.links=[]

    def remember(self,code,evidence):
        t=code["delta"]
        require(commutes(tuple(zip(*t))) and all(code["output"][state(t,x)]==y for x,y in evidence.items()),
                "Evidence contradicts proposed primitive")
        self.learned[key(code)]=code
        library=set()
        edges=[]
        a.factors(t,library,edges)
        composites={p for p,c,v in edges}
        new={child for child in library if key(child) not in composites}-self.atoms
        self.atoms.update(new)
        self.links.extend(edges)
        if new:self.bank=None
        return sorted(key(q) for q in new)

    def answer(self,evidence,mode,query):
        start=time.perf_counter_ns()
        info={}
        before=len(self.atoms)
        def ask(x):
            if x in evidence:return evidence[x]
            if len(info)>=12:return None
            info[x]=evidence[x]=query(x)
            return info[x]
        code=None
        route="scratch"
        proof=None
        if mode in ("library","online"):
            if self.bank is None:self.bank=a.catalogue(self.atoms)
            p=a.solve(self.bank,evidence)
            code=p['code']
            proof=p.get("proof")
            route="reuse"
        if not code and mode!="library":
            route="induction"
            p=ext.infer(evidence,allow_partial=True)
            if p["code"]:code=complete(p["code"],ask if mode!="passive" else None)
        added=[]
        if code and mode=="online":added=self.remember(code,evidence)
        return dict(code=code,route=route,proof=proof,added=added,atoms=before,
                    ns=time.perf_counter_ns()-start,queries=list(info.items()))
