"""Search for lost information by reusing and modifying previously discovered transformations."""
from functools import lru_cache
from itertools import product
import time,random
import numpy as np
from . import latent_algebra as a,translation_growth as ext,growing_language as g
from .algebra_session import paths,complete
from .paths import key,require


def substitutions(t):
    # Learn which measured symbol plays each role. Close reversible maps under composition.
    columns=set(zip(*t))
    if ext.reversible(t):
        while True:
            new={tuple(x[i] for i in y) for x in columns for y in columns}-columns
            if not new:break
            columns.update(new)
    for c in product(sorted(columns),repeat=4):
        table,_=g.canonical_machine(c)
        if table:yield table


def alternatives(atoms):
    reversible=set()
    fading=set()
    for t in atoms:
        if len(t)>5:continue
        if ext.reversible(t):
            reversible.update(substitutions(t))
        else:
            frontier={t}
            seen=set()
            while frontier:
                x=frontier.pop()
                if x in seen:continue
                seen.add(x)
                fading.update(substitutions(x))
                if len(x)<6:
                    frontier.update(y for y,_ in g.refine(x) if y not in seen)
    return sorted(fading,key=lambda t:(len(t),t)),sorted(reversible,key=lambda t:(len(t),t))


def collisions(pool,evidence):
    # A joint state cannot identify any oppositely labeled pair.
    if not pool:return []
    one=np.array([i for i,y in enumerate(evidence.values()) if y])
    zero=np.array([i for i,y in enumerate(evidence.values()) if not y])
    if not len(one) or not len(zero):return [0]*len(pool)
    states=np.array([[g.state(t,x) for x in evidence]for t in pool],dtype=np.uint8)
    neq=states[:,one,None]==states[:,None,zero]
    bits=np.packbits(neq.reshape(len(pool),-1),axis=1)
    return [int.from_bytes(b,"little") for b in bits]


def partial(t,evidence):
    out=[None]*len(t)
    for x,y in evidence.items():
        q=g.state(t,x)
        if out[q] not in (None,y):return None
        out[q]=y
    return dict(delta=t,output=tuple(out))


def recover(pools,evidence):
    left,right=pools
    best=None
    rank=(99,99)
    u=collisions(left,evidence)
    v=collisions(right,evidence)
    for i,x in enumerate(left):
        for j,y in enumerate(right):
            if u[i]&v[j]:continue
            pair=a.fuse(x,y,32)
            if not pair:continue
            t,p,q=pair
            code=partial(t,evidence)
            if not code:continue
            score=(len(t),code["output"].count(None))
            if score<rank:
                rank=score
                best=code,dict(left=x,right=y,projections=(p,q))
    return best


def challenge(code,evidence,ask):
    # Stress mergers by changing the length and by exercising each symbol separately.
    t=code["delta"]
    access=paths(t)
    rng=random.Random(631169)
    pool=sorted(access.values(),key=lambda x:(sum(x),x))
    for k in range(12):
        if k==0:w=[0]*4
        elif k<=8:
            w=list(pool[0 if k<=4 else rng.randrange(len(pool))])
            w[(k-1)%4]+=max(1,(27+k%3)-sum(w))
        else:
            z=rng.choices(range(4),k=26)
            w=[z.count(i)for i in range(4)]
        x=tuple(w)
        if sum(x)>31:continue
        y=ask(x)
        if y is None:break
        if code["output"][g.state(t,x)]!=y:return False
    return True


class Adaptive:
    def __init__(self,atoms):
        self.base=set(atoms)
        self.atoms=set(atoms)
        self.exact={}
        self.bank=None
        self.pools=None
        self.links=[]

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
        proof=None
        rejected=0
        added=[]
        if mode=="adaptive":
            for t in self.exact:
                y=g.fit(t,evidence)
                if y is not None:
                    code=dict(delta=t,output=y)
                    break
            if not code:
                if self.bank is None:self.bank=a.catalogue(self.atoms)
                p=a.solve(self.bank,evidence)
                code=p["code"]
                proof=p.get("proof")
            if code and not challenge(code,evidence,ask):
                rejected+=1
                code=proof=None
        route="reuse"
        if not code:
            route="induction"
            result=ext.infer(evidence,allow_partial=True)
            if result["code"]:code=complete(result["code"],ask)
            if code and not challenge(code,evidence,ask):
                rejected+=1
                code=None
        if not code and mode in ("adaptive","static"):
            route="repair"
            if self.pools is None:self.pools=alternatives(self.base)
            result=recover(self.pools,evidence)
            if result:
                candidate,proof=result
                code=complete(candidate,ask)
                if code and not challenge(code,evidence,ask):
                    rejected+=1
                    code=None
        if code:
            t=code["delta"]
            require(all(code["output"][g.state(t,x)]==y for x,y in evidence.items()),"Refuted answer")
            if mode=="adaptive" and t not in self.exact:
                self.exact[t]=True
                if route!="reuse":
                    library=set()
                    edges=[]
                    a.factors(t,library,edges)
                    composites={p for p,c,v in edges}
                    new={child for child in library if key(child) not in composites and len(child)<=5}-self.atoms
                    self.links.extend(edges)
                    self.atoms.update(new)
                    added=sorted(key(q)for q in new)
                    if new:self.bank=None
        return dict(code=code,route=route,proof=proof,added=added,atoms=before,rejected=rejected,
                    ns=time.perf_counter_ns()-start,queries=list(info.items()))
