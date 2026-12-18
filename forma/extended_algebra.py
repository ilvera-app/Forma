"""Relabel and lengthen learned trajectories. Resolve alternative explanations before committing."""
from itertools import product
import numpy as np
from . import revise_algebra as r,latent_algebra as a,growing_language as g
from .algebra_session import paths
from .paths import key


def extend(atoms):
    left,right=r.alternatives(atoms)
    # A reversible generator that visits every state can be lengthened by splitting its return edge.
    cycles=set()
    cycles_t=set()
    for t in atoms:
        for col in zip(*t):
            order=[0]
            while col[order[-1]] not in order:order.append(col[order[-1]])
            if len(order)==len(t) and col[order[-1]]==0:cycles.add(len(t))
    if cycles:
        for n in range(max(cycles)+1,9):
            terms=[tuple((q+j)%n for q in range(n))for j in range(n)]
            for cols in product(terms,repeat=4):
                t,_=g.canonical_machine(cols)
                if t:cycles_t.add(t)
    return left,sorted(set(left+right)|cycles_t,key=lambda x:(len(x),x))


def clashes(pool,evidence):
    x=np.array(list(evidence),dtype=np.int32)
    y=np.array(list(evidence.values()))
    batch=np.zeros((len(pool),9,4),dtype=np.uint8)
    for i,t in enumerate(pool):batch[i,:len(t)]=t
    q=np.zeros((len(pool),len(x)),dtype=np.uint8)
    index=np.arange(len(pool))[:,None]
    for j in range(4):
        for k in range(x[:,j].max()):
            mask=x[:,j]>k
            q[:,mask]=batch[index,q[:,mask],j]
    result=[]
    for block in np.array_split(q,8):
        same=block[:,y==0][:,:,None]==block[:,y==1][:,None,:]
        result.extend(int.from_bytes(b,"little") for b in np.packbits(same.reshape(len(block),-1),axis=1))
    return result


def search(pools,ev,ask):
    left,right=pools
    u,v=clashes(left,ev),clashes(right,ev)
    candidates={}
    for i,x in enumerate(left):
        for j,y in enumerate(right):
            if u[i]&v[j] or len(x)*len(y)>40:continue
            pair=a.fuse(x,y,32)
            if not pair:continue
            t,p,q=pair
            if t not in candidates:
                candidates[t]=dict(left=x,right=y,projections=(p,q))
    # Prefer measurable contrasts between alternative hidden dimensions.
    if not candidates:return None
    ranked=sorted(candidates,key=lambda t:(len(t),t))[:128]
    samples=set()
    for t in ranked:samples.update(paths(t).values())
    for i in range(4):
        for n in (1,2,3,4,8,15,23):
            samples.add(tuple(n*int(j==i)for j in range(4)))
    for _ in range(13):
        viable=[]
        for t in ranked:
            code=r.partial(t,ev)
            if code:viable.append(code)
        if not viable:return None
        ranked=[c["delta"] for c in viable]
        selected=min(viable,key=lambda c:(len(c["delta"]),c["output"].count(None)))
        def vote(x):
            z=o=unknown=0
            for c in viable:
                y=c["output"][g.state(c["delta"],x)]
                if y==0:z+=1
                elif y==1:o+=1
                else:unknown+=1
            return (min(z,o),unknown,-sum(x),x)
        if len(viable)==1:break
        best=max((vote(x) for x in samples if x not in ev),default=None)
        if not best or not (best[0] or best[1]):break
        if ask(best[-1]) is None:break
    return selected,candidates[selected["delta"]]

from .revise_algebra import time,challenge,complete,require,ext

class Extended:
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
            if self.pools is None:self.pools=extend(self.base)
            result=search(self.pools,evidence,ask)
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
