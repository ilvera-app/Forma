"""Share *response laws* between different temporal states, including dense finite alphabets."""
from .transfer_rules import Hybrid
from .unified import run,Session,Empty,output
import random

class Adaptive(Hybrid):
    def __init__(self,probe,budget,seed,width,mode="automatic"):
        super().__init__(probe,budget,seed,"reuse")
        self.width=width
        self.domain=1<<width
        self.enumerate=self.domain*2<=budget and mode!="sparse"
        self.merge=mode!="separate"
        self.catalog=[]
        self.chosen={}
        self.partial={}
    def ask(self,w,x):
        return super().ask(w,x%self.domain)
    def lookup(self,w):
        if not self.enumerate:return super().lookup(w)
        if w in self.chosen:return self.chosen[w]
        data=self.log.setdefault(w,{})
        options=[rule for rule in self.catalog if all(rule[2][x]==v for x,v in data.items())]if self.merge else []
        while len(options)>1:
            # Seek an input that divides remaining explanations approximately in half.
            scores=[sum(row[2][x]for row in options)for x in range(self.domain)]
            x=max(range(self.domain),key=lambda j:min(scores[j],len(options)-scores[j]))
            value=self.ask(w,x)
            options=[row for row in options if row[2][x]==value]
            self.stats["vote"]+=1
        if options and self.n+12<self.budget:
            # Try representatives of the observed column classes and both sides of their boundaries.
            points=set()
            for row in self.catalog:
                v=row[2]
                for j in range(1,len(v)):
                    if v[j-1]!=v[j]:points.update((j-1,j))
            if len(points)>12:points=set(self.rng.sample(sorted(points),12))
            for j in sorted(points):
                if self.ask(w,j)!=options[0][2][j]:
                    options=[]
                    break
        if options:
            self.stats["aliased"]+=1
            r=options[0]
        else:
            if self.merge:
                # A constant law is cheap to propose, but remains falsifiable.
                for j in [self.domain-1,*range(0,self.domain,max(1,self.domain//32))]:
                    if self.ask(w,j)!=self.ask(w,0):break
                if len(set(data.values()))==1:
                    r=["local",list(range(self.width)),[data[0]]*self.domain]
                    if r not in self.catalog:self.catalog.append(r)
                    self.chosen[w]=r
                    self.stats["provisional_constant"]+=1
                    return r
            if self.n+self.domain-len(data)+80>self.budget and self.merge:
                return self.interpolate(w)
            if self.n+self.domain-len(data)>self.budget:
                # Try structural learning if enumeration would exhaust the remaining budget.
                self.stats["compressed"]+=1
                return super().lookup(w)
            r=["local",list(range(self.width)),[self.ask(w,x)for x in range(self.domain)]]
            if r not in self.catalog:self.catalog.append(r)
            self.stats["inventoried"]+=1
        self.chosen[w]=r
        return r
    def interpolate(self,w):
        # Treat the ordering of a finite measurement as an additional possible
        # coordinate. Interpolate only a provisional program. Reopen on any conflict.
        log=self.log[w]
        step=max(1,int(self.domain**.5))
        for x in range(0,self.domain,step):self.ask(w,x)
        self.ask(w,self.domain-1)
        while True:
            order=sorted(log)
            gap=next(((a+b)//2 for a,b in zip(order,order[1:])if b-a>1 and log[a]!=log[b]),None)
            if gap is None:break
            self.ask(w,gap)
        out=[]
        for i in range(self.domain):
            if i in log:value=log[i]
            out.append(value)
        rule=["local",list(range(self.width)),out]
        self.chosen[w]=rule
        self.partial[w]=True
        self.stats["interpolated"]+=1
        return rule
    def repair(self,w,x,rule):
        if self.enumerate and w in self.chosen:
            del self.chosen[w]
            self.stats["revoked_alias"]+=1
            return
        return super().repair(w,x,rule)
    def build(self):
        super().build()
        if not self.enumerate or not self.merge:return
        # A newly discovered way to distinguish outputs is useful on other
        # incoming paths too. Build a small separating panel for all learned laws.
        choices=[v[2]for v in self.model["rules"]if v[0]=="local"and len(v[2])==self.domain]
        pairs=[(a,b)for i,a in enumerate(choices)for b in choices[:i]if a!=b]
        self.panel=[]
        while pairs:
            x=max(range(self.domain),key=lambda j:sum(a[j]!=b[j]for a,b in pairs))
            self.panel.append(x)
            pairs=[(a,b)for a,b in pairs if a[x]==b[x]]
        # Recombine tests over earlier prefixes when a newly inferred sensor
        # can distinguish continuations the previous panel could not see.
        from collections import deque
        tests=[]
        edges=self.model["edges"]
        for i in range(len(edges)):
            for j in range(i):
                seen={(i,j)}
                queue=deque([(i,j,())])
                while queue:
                    u,v,s=queue.popleft()
                    x=next((x for x in self.panel if output(self.model["rules"][u],x)!=output(self.model["rules"][v],x)),None)
                    if x is not None:
                        if (s,x)not in tests:tests.append((s,x))
                        break
                    for a in range(4):
                        dest=edges[u][a],edges[v][a]
                        if dest[0]!=dest[1]and dest not in seen:
                            seen.add(dest)
                            queue.append((*dest,s+(a,)))
        self.agenda=[(w+(a,)+s,x) for s,x in reversed(tests)for w in reversed(self.reps)for a in range(4)]
    def candidate(self):
        if not self.enumerate:return super().candidate()
        if self.merge:
            while self.agenda:
                w,x=self.agenda.pop()
                if x not in self.log.get(w,{}):return w,x
        # Test agreement on unmeasured inputs at representative histories as
        # well as on incoming transitions. Never assume equal present = equal future.
        r=self.rng
        w=r.choice(self.reps)
        z=r.random()
        if z<.4:w+=tuple(r.choices(range(4),k=r.randint(2,10)))
        elif z<.75:w+=(r.randrange(4),)
        x=r.randrange(self.domain)
        if self.catalog and r.random()<.55:
            rule=r.choice(self.catalog)[2]
            borders=[j for j in range(1,len(rule))if rule[j-1]!=rule[j]]
            if borders:x=(r.choice(borders)+r.choice([-1,0]))%self.domain
        return w,x

def solve(observe,seed,width=12,budget=1200,mode="automatic"):
    if not 1<=width<=12:raise ValueError("supported width is 1..12")
    learner=Adaptive(observe,budget-96,seed,width,mode)
    model=learner.train()
    errors=sum(run(model,w,x)!=y for w,c in learner.log.items()for x,y in c.items())
    varied=len({y for c in learner.log.values()for y in c.values()})>1
    learner.budget=budget
    misses=0
    rng=random.Random(seed+87713)
    while learner.n<budget:
        w=tuple(rng.choices(range(4),k=rng.randint(0,20)))
        x=rng.randrange(4096)%learner.domain
        if x in learner.log.get(w,{}):continue
        misses+=run(model,w,x)!=learner.ask(w,x)
    return dict(model=model,release=varied and not misses and not errors,errors=errors,misses=misses,
                diagnostics=learner.stats,probes=learner.n,work=learner.steps)
