"""Learn a joint dynamic system by inventing observable state coordinates from contradictions."""
from collections import defaultdict
import random
from . import dynamics as d,coordinates,latent
from .paths import require


class Tree:
    def __init__(self,reader):
        self.reader=reader
        self.tests=[()]
        self.children=[{}]
        self.reps=[]
        self.leaves={}
        self.edges={}
        self.model=None
        self.splits=[]

    def classify(self,x):
        j=0
        while self.tests[j] is not None:
            y=self.reader(x+self.tests[j])
            if y not in self.children[j]:
                self.children[j][y]=len(self.tests)
                self.leaves[x]=len(self.tests)
                self.tests.append(None)
                self.children.append(x)
                self.reps.append(x)
            j=self.children[j][y]
        return self.children[j]

    def close(self):
        self.classify(())
        for r in self.reps:
            for a in range(self.reader.width):
                x=r+(a,)
                self.edges[x]=self.classify(x)
        index={x:i for i,x in enumerate(self.reps)}
        self.model=d.Dynamics(tuple(self.reader(r) for r in self.reps),
            tuple(tuple(index[self.edges[r+(a,)]] for a in range(self.reader.width)) for r in self.reps))

    def split(self,path):
        prefix=[()]
        for a in path:prefix.append(self.edges[prefix[-1]+(a,)])
        def result(i):return self.reader(prefix[i]+path[i:])
        lo,hi=0,len(path)
        while hi-lo>1:
            mid=(lo+hi)//2
            if result(mid)==result(lo):lo=mid
            else:hi=mid
        x=prefix[lo]+(path[lo],)
        old=prefix[hi]
        test=path[hi:]
        u,v=result(lo),result(hi)
        require(u!=v and x!=old and x not in self.leaves and test,"Invalid state split")
        j=self.leaves[old]
        self.tests[j]=test
        self.children[j]={}
        require(self.classify(old)==old and self.classify(x)==x,"Lost distinction")
        self.reps.pop(-2)
        self.splits.append([x,old,test,u,v])

    def investigate(self,seed,policy):
        rng=random.Random(seed)
        while True:
            self.close()
            bad=next((x for x,y in self.reader.responses.items() if self.model.forecast(x)!=y),None)
            if bad is None:
                # Challenge equivalences near the new boundary before trying longer trajectories.
                todo=[x+(a,) for x in self.edges for a in range(self.reader.width)
                      if x not in self.leaves and x+(a,) not in self.reader.responses]
                rng.shuffle(todo)
                if policy=="contrast":
                    frequency=defaultdict(int)
                    for x in self.edges.values():frequency[x]+=1
                    todo.sort(key=lambda t:(frequency[self.edges[t[:-1]]],-len(t)))
                while True:
                    if todo and (policy=="contrast" or rng.random()>.3):
                        path=todo.pop()
                    else:
                        path=tuple(rng.choices(range(self.reader.width),k=rng.randint(6,11)))
                    if self.reader(path)!=self.model.forecast(path):
                        bad=path
                        break
            self.split(bad)


def acquire(observe,source,preference,seed,*,budget=384,actions=2000,policy="contrast"):
    def checked(x):
        if raw.events+len(x)>actions:raise coordinates.StopActions
        return observe(x)
    raw=d.Instrument(3,checked,source,budget)
    t=Tree(raw)
    try:t.investigate(seed,policy)
    except (d.Exhausted,coordinates.StopActions):pass
    m=t.model
    return latent.signed(dict(source=source,added=raw.cost,steps=raw.events,model=m.pack() if m else None,
                records=raw.transcript()["observations"],splits=t.splits,
                conflicts=sum(not m or m.forecast(x)!=y for x,y in raw.responses.items())))
