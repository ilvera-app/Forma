"""Learn a reusable computation independently of the coordinates on which it acts."""
from .unified import Session,output,SIZE,itertools
from functools import lru_cache
import numpy as np

@lru_cache(maxsize=12)
def projections(k):
    roles=np.array(list(itertools.combinations(range(12),k)),dtype=np.int16)
    codes=np.zeros((SIZE,len(roles)),dtype=np.uint8)
    for i in range(k):
        codes|=((((np.arange(SIZE)[:,None]>>roles[:,i])&1)<<i).astype(np.uint8))
    return roles,codes

def canonical_axes(rule):
    _,axes,cells=rule
    return tuple(cells[sum(((u>>sorted(axes).index(a))&1)<<i for i,a in enumerate(axes))]
                 for u in range(len(cells)))

class Hybrid(Session):
    def __init__(self,*args):
        super().__init__(*args)
        self.limit=7
        self.templates={}
        self.bound={}
        self.uses=[]
        self.refuted=set()
    def lookup(self,w):
        if w in self.bound:return self.bound[w]
        rule=super().lookup(w)
        if self.arm!="wide" and rule[0]=="local" and len(rule[1])>=2:
            cells=canonical_axes(rule)
            self.templates.setdefault(cells,(w,len(rule[1])))
        return rule
    def reuse(self,w):
        data=self.log[w]
        for cells,(owner,k)in reversed(self.templates.items()):
            if owner==w or k<len(self.axes[w]) or (w,cells)in self.refuted:continue
            roles,code=projections(k)
            ys=np.array(cells,dtype=np.int8)
            alive=np.arange(len(roles))
            for x,y in data.items():
                alive=alive[ys[code[x,alive]]==y]
                if not len(alive):break
            if not len(alive):
                self.refuted.add((w,cells))
                continue
            cost=self.n
            while len(alive)>1:
                if self.arm=="novote":
                    probes=self.rng.sample(range(SIZE),1)
                else:probes=self.rng.sample(range(SIZE),48)
                labels=ys[code[np.ix_(probes,alive)]]
                score=labels.sum(1)
                gain=np.minimum(score,len(alive)-score)
                if not gain.max():
                    # Find a guaranteed separating input, or merge equivalent bindings.
                    left=ys[code[:,alive[0]]]
                    other=next((x for x in alive[1:]if not np.array_equal(left,ys[code[:,x]])),None)
                    if other is None:
                        alive=alive[:1]
                        break
                    probes=np.flatnonzero(left!=ys[code[:,other]])
                    x=int(probes[self.rng.randrange(len(probes))])
                else:x=probes[int(gain.argmax())]
                y=self.ask(w,x)
                alive=alive[ys[code[x,alive]]==y]
                if not len(alive):break
            self.stats["binding_tests"]+=self.n-cost
            if not len(alive):
                self.refuted.add((w,cells))
                continue
            self.bound[w]=["local",roles[alive[0]].tolist(),list(cells)]
            self.uses.append([owner,w,self.n,len(roles),self.n-cost])
            self.stats["reused"]+=1
            return True
        return False

    def repair(self,w,x,rule):
        if w in self.bound:
            self.stats["revoked"]+=1
            self.refuted.add((w,tuple(self.bound.pop(w)[2])))
        if w not in self.diagrams and self.reuse(w):return
        local=super().lookup(w)
        wrong=next((u for u,y in self.log[w].items()if output(local,u)!=y),None)
        if wrong is not None:super().repair(w,wrong,local)
