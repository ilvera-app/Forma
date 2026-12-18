"""Learn which generalized procedures to retain using only past per-task activations."""
from collections import OrderedDict
import math
from . import trajectory_compiler as tc,ordered_retention as base
from .retention import minimize
from .paths import key


class Activation:
    # Each expert estimates reappearance with a different forgetting rate.
    def __init__(self):
        self.decay=(.15,.55,.80,.93,.985,1.)
        self.losses=[0.]*len(self.decay)
        self.counts=OrderedDict()
        self.weights=[1/len(self.decay)]*len(self.decay)

    def update(self,k):
        totals=[sum(col)for col in zip(*self.counts.values())] if self.counts else [0]*len(self.decay)
        if k in self.counts:
            for j,(a,b)in enumerate(zip(self.counts[k],totals)):
                self.losses[j]=.955*self.losses[j]-math.log((a+.02)/(b+.02*len(self.counts)))
        mass=[math.exp(-.6*(v-min(self.losses)))for v in self.losses]
        self.weights=[v/sum(mass)for v in mass]
        for c in self.counts.values():
            for j,d in enumerate(self.decay):c[j]*=d
        if k:
            old=self.counts.pop(k,[0.]*len(self.decay))
            self.counts[k]=[v+1 for v in old]
        if len(self.counts)>64:self.counts.popitem(last=False)

    def scores(self):
        totals=[sum(col)for col in zip(*self.counts.values())]
        return {k:sum(w*a/(b+1e-12)for a,b,w in zip(c,totals,self.weights)) for k,c in self.counts.items()}


def lift(template,t):
    # Evaluate the same composition at two sizes. Keep it only if the first
    # realizes the entire new measurement, then infer a size-varying procedure.
    n=len(t)
    a=base.render(template,n)
    b=base.render(template,n+2)
    if not a or not b:return None
    cols=list(zip(*t))
    basis=list(zip(zip(*a),zip(*b)))
    options=dict(basis)
    frontier=basis
    for _ in range(4):
        if all(c in options for c in cols):
            alt=tuple(zip(*(options[c]for c in cols)))
            result=base.align(base.runs(t),base.runs(alt),n,n+2)
            if result and base.render(result,n)==t:return result
            return None
        new=[]
        for x,y in frontier:
            for u,v in basis:
                a1=tc.compose(x,u)
                if a1 not in options:
                    options[a1]=tc.compose(y,v)
                    new.append((a1,options[a1]))
        frontier=new
    return None


class Portfolio(tc.Compiler):
    def __init__(self,mode,cap=6):
        super().__init__(mode,cap)
        self.activations=Activation()
        self.chosen=None
        self.evictions=0

    def remember(self,model,origin):
        self.tick+=1
        self.chosen=None
        if self.mode=="frozen" and self.tick>6:return
        if not model:return
        t=minimize(dict(delta=model.transitions,output=model.output))
        k=key(t)
        self.pred.observe(k)
        active=None
        parents=None
        for a,u in base.orderings(t):
            for p in reversed(self.programs):
                if base.render(p,len(t))==u:
                    active=p
                    break
            if not active:
                for z,r in reversed(self.rows.items()):
                    if len(r)==len(t):continue
                    for b,v in base.orderings(r):
                        if a!=b:continue
                        c=base.align(base.runs(u),base.runs(v),len(u),len(v))
                        if c and base.render(c,len(u))==u and base.render(c,len(v))==v:
                            active=c
                            parents=(k,z)
                            break
                    if active:break
            if not active:
                for p in reversed(self.programs):
                    active=lift(p,u)
                    if active:
                        parents=(k,key(p))
                        break
            if active:break
        self.chosen=key(active) if active else None
        self.activations.update(self.chosen)
        if active:
            if active not in self.programs:self.programs[active]=parents
            elif self.mode!="fifo" and self.tick>6:
                self.programs[active]=self.programs.pop(active)
        if len(self.programs)>3 and self.mode!="all":
            if self.mode=="learned":
                scores=self.activations.scores()
                victim=min(self.programs,key=lambda p:scores.get(key(p),0.))
            elif self.mode=="lfu":
                victim=min(self.programs,key=lambda p:self.activations.counts.get(key(p),[0])[-1])
            else:victim=next(iter(self.programs))
            del self.programs[victim]
            self.evictions+=1
        self.rows[k]=t
        self.rows.move_to_end(k)
        if len(self.rows)>self.cap:del self.rows[min(self.rows,key=self.pred.estimate)]
        self.catalog=None

    def answer(self,*args,**kwargs):
        p=super().answer(*args,**kwargs)
        p.update(active=self.chosen,evictions=self.evictions,bank=[key(t)for t in self.programs],
                 weights=self.activations.weights)
        return p
