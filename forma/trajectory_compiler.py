"""Learn an executable procedure from past transition tables, then recombine individual actions."""
import random,time
from collections import Counter
from . import ordered_retention as base,dynamics as d,coordinates
from .paths import key


def compose(left,right):
    return tuple(right[i]for i in left)


def vocabulary(table,level=3):
    letters=list(dict.fromkeys(zip(*table)))
    pool=dict.fromkeys(letters,1)
    frontier=letters
    for _ in range(level):
        new=[]
        for a in frontier:
            for b in letters:
                x=compose(a,b)
                if x not in pool:
                    pool[x]=pool[a]+1
                    new.append(x)
        frontier=new
    return pool


def separate(options,labels):
    def gain(i):
        c=Counter(labels[min(len(labels)-1,q+i)] for q in options)
        return (len(options)**2-sum(v*v for v in c.values()))/(1+i)
    best=0
    for k in range(len(labels)):
        if gain(k)>gain(best):best=k
        if gain(best)>=len(options)**2/(k+2):break
    return best


def acquire_column(raw,action,axis,labels,pool):
    n=len(labels)
    observed={}
    def sense(i,k):
        return raw((axis,)*i+(action,)+(axis,)*k)
    def identify(i):
        if i not in observed:
            left=list(range(n))
            while len(left)>1:
                k=separate(left,labels)
                y=sense(i,k)
                after=[q for q in left if labels[min(n-1,q+k)]==y]
                if not after or len(after)==len(left):return None
                left=after
            observed[i]=left[0]
        return observed[i]
    live=list(pool)
    # Query an accessible state on which competing programs disagree.
    while len(live)>1:
        def score(i):
            counts=Counter(c[i]for c in live)
            return (len(live)**2-sum(k*k for k in counts.values()))/(3+i)
        j=max(range(n),key=score)
        target=identify(j)
        if target is None:return None
        live=[c for c in live if c[j]==target]
    if live:
        candidate=live[0]
        for j in (0,n-1,n//2):
            if sense(j,0)!=labels[candidate[j]]:
                live=[]
                break
        if live:return candidate
    # Residual induction via adaptive interval subdivision, independent of symbol names.
    def fill(a,b):
        x,y=identify(a),identify(b)
        if x is None or y is None:return None
        if x==y:return [x]*(b-a+1)
        if b==a+1:return [x,y]
        k=(a+b)//2
        l=fill(a,k)
        if not l:return None
        r=fill(k,b)
        return l[:-1]+r if r else None
    result=fill(0,n-1)
    return tuple(result) if result else None


class Compiler(base.Ordered):
    def __init__(self,mode,cap=6):
        super().__init__(mode,cap)
        self.last=None
        self.compiled={}

    def hypothesize(self,raw,seed):
        # Only activate if measured, aligned programs establish a spanning trajectory
        # ending at a fixed point. Neither action meanings nor output labels are known.
        checkpoints=(2,5,10,19,40)
        def extent(a):
            curve=[raw((a,)*k)for k in checkpoints]
            return max([k for k,y in zip(checkpoints,curve) if y!=curve[-1]]+[0]),len(set(curve))
        axes=sorted(range(4),key=extent,reverse=True)
        for axis in axes[:2]:
            if raw.events>1200:break
            labels=[raw(())]
            end=raw((axis,)*40)
            for k in range(1,41):
                labels.append(raw((axis,)*k))
                if labels[-1]==end and all(y==end for x,y in raw.responses.items()
                         if len(x)>k and all(j==axis for j in x)):
                    if all(raw((axis,)*(k+s))==end for s in (1,2,3)):break
            n=len(labels)
            if n<3 or n>40 or labels[-1]!=end:continue
            for template in reversed(self.programs):
                hypothesis=base.render(template,n)
                if not hypothesis:continue
                for a,t in base.orderings(hypothesis):
                    if a!=axis or t[-1][a]!=n-1:continue
                    candidate=d.Dynamics(tuple(labels),t)
                    if any(candidate.forecast(x)!=y for x,y in raw.responses.items()):continue
                    rng=random.Random(seed)
                    probes=[x+(j,)for x in candidate.access.values()for j in range(4)
                            if x+(j,) not in raw.responses]
                    rng.shuffle(probes)
                    probes=probes[:20]+[tuple(rng.choices(range(4),k=rng.randint(9,18)))for _ in range(12)]
                    if all(candidate.forecast(x)==raw(x)for x in probes):
                        self.last="specialized"
                        return candidate
            bank={}
            first=None
            for template in reversed(self.programs):
                t=base.render(template,n)
                if not t:continue
                for a,normalized in base.orderings(t):
                    if normalized[-1][a]!=n-1:continue
                    first=tuple(row[a]for row in normalized)
                    k=(template,n,a)
                    if k not in self.compiled:self.compiled[k]=vocabulary(normalized)
                    bank.update(self.compiled[k])
            if not first:continue
            cols=[]
            for j in range(4):
                col=first if j==axis else acquire_column(raw,j,axis,labels,bank)
                if not col:break
                cols.append(col)
            if len(cols)!=4:continue
            m=d.Dynamics(tuple(labels),tuple(zip(*cols)))
            if any(m.forecast(x)!=y for x,y in raw.responses.items()):continue
            rng=random.Random(seed)
            tests=[x+(a,) for x in m.access.values()for a in range(4)if x+(a,) not in raw.responses]
            rng.shuffle(tests)
            tests=tests[:10]+[tuple(rng.choices(range(4),k=rng.randint(9,18)))for _ in range(10)]
            if all(m.forecast(x)==raw(x)for x in tests):return m
        return None

    def answer(self,observe,seed,budget=384,actions=2000):
        if not self.programs or self.mode=="previous":return super().answer(observe,seed,budget,actions)
        start=time.perf_counter_ns()
        def checked(x):
            if raw.events+len(x)>actions:raise coordinates.StopActions
            return observe(x)
        raw=d.Instrument(4,checked,"anonymous",budget)
        model=None
        self.last="compiled"
        try:model=self.hypothesize(raw,seed)
        except (d.Exhausted,coordinates.StopActions):pass
        route=self.last
        if not model and raw.events<actions*.54:
            tree=base.sm.Tree(raw)
            try:tree.investigate(seed,"contrast")
            except (d.Exhausted,coordinates.StopActions):pass
            model=tree.model
            route="scratch"
        if model and any(model.forecast(x)!=y for x,y in raw.responses.items()):model=None
        self.remember(model,route)
        # Discard compiled artifacts whose parents have been forgotten.
        self.compiled={k:v for k,v in self.compiled.items() if k[0] in self.programs}
        return dict(code=dict(delta=model.transitions,output=model.output) if model else None,
                    route=route,probes=raw.cost,steps=raw.events,rejected=int(not model),entries=list(self.rows),
                    programs=len(self.programs),ns=time.perf_counter_ns()-start)
