"""Learn missing state as pairs of histories distinguished by a measured future.
The evidence index stores every split of a measured word. No state labels are supplied.
"""
from collections import defaultdict, Counter
import random

from . import dynamics as d,coordinates,relational
from .paths import key,require


class Aliases:
    def __init__(self,reader):
        self.reader=reader
        self.future=defaultdict(dict)
        self.reps=[()]
        self.model=None
        self.witness=[]
        self.edges={}
        for path,y in reader.responses.items():self.index(path,y)

    def index(self,path,y):
        for j in range(len(path)+1):
            self.future[path[:j]][path[j:]]=y

    def ask(self,path):
        if path in self.reader.responses:return self.reader.responses[path]
        y=self.reader(path)
        self.index(path,y)
        return y

    def contrast(self,x,z):
        a,b=self.future[x],self.future[z]
        if len(a)>len(b):a,b=b,a
        return next((t for t,y in a.items() if b.get(t,y)!=y),None)

    def choices(self,x):
        return [r for r in self.reps if self.future[r][()]==self.future[x][()] and self.contrast(x,r) is None]

    def distinguish(self,x,candidates):
        # Greedily maximize pairs that this next intervention can separate.
        tests=defaultdict(Counter)
        known=self.future[x]
        for r in candidates:
            for t,y in self.future[r].items():
                if t not in known:tests[t][y]+=1
        def gain(t):
            c=tests[t]
            n=sum(c.values())
            return (n*n-sum(k*k for k in c.values()))/(len(x)+len(t))
        test=max(tests,key=gain)
        require(gain(test)>0,"Two representatives have no distinguishing evidence")
        self.ask(x+test)

    def close(self):
        self.ask(())
        while True:
            states={r:i for i,r in enumerate(self.reps)}
            frontier=[r+(a,) for r in self.reps for a in range(self.reader.width) if r+(a,) not in states]
            for x in frontier:self.ask(x)
            options={x:self.choices(x) for x in frontier}
            fresh=next((x for x,c in options.items() if not c),None)
            if fresh is None:
                # A transition can be resolved without buying a full row of tests.
                for x,c in options.items():
                    c=self.choices(x)
                    while len(c)>1:
                        self.distinguish(x,c)
                        c=self.choices(x)
                    if not c:
                        fresh=x
                        break
                    options[x]=c
            if fresh is None:
                # A late query can also disprove an earlier assignment.
                fresh=next((x for x,c in options.items() if self.contrast(x,c[0]) is not None),None)
            if fresh is not None:
                if len(self.reps)>=128:raise d.Exhausted("Representation limit")
                other=[r for r in self.reps if self.ask(r)==self.ask(fresh)]
                if other:
                    r=max(other,key=lambda r:len(self.contrast(fresh,r)))
                    t=self.contrast(fresh,r)
                    self.witness.append(dict(left=fresh,right=r,test=t,observed=[self.ask(fresh+t),self.ask(r+t)]))
                self.reps.append(fresh)
                continue
            self.edges={x:c[0] for x,c in options.items()}
            index=dict(states)
            index.update({x:states[r] for x,r in self.edges.items()})
            self.model=d.Dynamics(tuple(self.ask(r) for r in self.reps),
                 tuple(tuple(index[r+(a,)] for a in range(self.reader.width)) for r in self.reps))
            # A complete hypothesis must also explain earlier multi-step paths.
            bad=next((x for x,y in self.reader.responses.items() if self.model.forecast(x)!=y),None)
            if bad is None:return
            self.expose(bad)

    def expose(self,path):
        # Find two histories that the model merged but the instrument separates.
        prefix=[0]
        for a in path:prefix.append(self.model.transitions[prefix[-1]][a])
        def result(i):return self.ask(self.reps[prefix[i]]+path[i:])
        lo,hi=0,len(path)
        while hi-lo>1:
            j=(lo+hi)//2
            if result(j)==result(lo):lo=j
            else:hi=j
        require(result(lo)!=result(hi),"Unsubstantiated split")

    def investigate(self,seed,rate=.3):
        rng=random.Random(seed)
        self.close()
        while self.reader.cost<self.reader.budget:
            probes=[x+(a,) for x in self.edges for a in range(self.reader.width)
                    if x+(a,) not in self.reader.responses]
            rng.shuffle(probes)
            while self.reader.cost<self.reader.budget:
                if probes and rng.random()>=rate:
                    path=probes.pop()
                else:
                    path=tuple(rng.choices(range(self.reader.width),k=rng.randint(6,11)))
                    if path in self.reader.responses:continue
                if self.ask(path)!=self.model.forecast(path):
                    self.expose(path)
                    self.close()
                    break


def acquire(observe,source,preference,seed,*,budget=384,actions=2000,mode="full",prior=None):
    require(mode in ("full","joint"),"Unknown mode")
    require(not prior or (prior["source"]==source and prior["digest"]==key({k:v for k,v in prior.items()
            if k!="digest"})),"Invalid prior")
    previous=prior.get("records",[]) if prior else []
    def checked(x):
        if reader.events+len(x)>actions:raise coordinates.StopActions
        y=d.effect(observe(x))
        require(y<4,"Unknown sensor")
        return y
    reader=d.Instrument(3,checked,source,len(previous)+budget)
    reader.responses={tuple(x):y for x,y in previous}
    model=None
    solver=None
    rng=random.Random(seed)
    try:
        if mode=="full":
            enc,_=coordinates.basis(reader)
            while reader.cost<min(125,reader.budget):
                parts=relational.fit_parts(reader,enc,45)
                if not all(parts):break
                model=relational.decode(parts,enc)
                if not model:break
                while reader.cost<reader.budget:
                    path=tuple(rng.choices(range(3),k=rng.randint(5,10)))
                    if reader(path)!=model.forecast(path):break
        if reader.cost<reader.budget:
            solver=Aliases(reader)
            solver.investigate(seed)
    except (d.Exhausted,coordinates.StopActions):pass
    if solver and solver.model:model=solver.model
    bad=sum(not model or model.forecast(x)!=y for x,y in reader.responses.items())
    out=dict(source=source,mode=mode,records=reader.transcript()["observations"],steps=reader.events,
             added=reader.cost-len(previous),conflicts=bad,model=model.pack() if model else None,
             witnesses=solver.witness if solver else [],parent=prior.get("digest") if prior else None)
    return dict(out,digest=key(out))
