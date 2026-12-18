"""A single counterexample loop over time and measurement. No device imports."""
from .temporal import Tree,Empty
from .reason import identify,SIZE
from collections import Counter
import random,itertools

def run(model,w,x):
    i=0
    for a in w:i=model["edges"][i][a]
    return output(model["rules"][i],x)

def output(rule,x):
    if rule[0]=="local":
        return rule[2][sum(((x>>j)&1)<<i for i,j in enumerate(rule[1]))]
    i=0
    for k,row in enumerate(rule[1]):i=row[i][(x>>k)&1]
    return i

def seek(ask,w,x,y):
    # Find a pair with opposite answers one coordinate apart.
    a,b=ask(w,x),ask(w,y)
    assert a!=b
    while (x^y).bit_count()>1:
        bits=[1<<i for i in range(12)if (x^y)>>i&1]
        z=x^sum(bits[::2])
        if ask(w,z)==a:x=z
        else:y=z
    return (x^y).bit_length()-1,x

class Diagram:
    """A state at depth k represents interchangeable partial assignments.
    Learn new states by finding a completion that distinguishes two prefixes."""
    def __init__(self):
        self.tests=[[]for _ in range(12)]
    def build(self,f):
        layers=[]
        reps=[[0]]
        for k in range(12):
            new={}
            row=[]
            for p in reps[k]:
                pair=[]
                for b in (0,1):
                    q=p|(b<<k)
                    if k==11:pair.append(f(q))
                    else:
                        signature=tuple(f(q|s)for s in self.tests[k+1])
                        new.setdefault(signature,(len(new),q))
                        pair.append(new[signature][0])
                row.append(pair)
            layers.append(row)
            reps.append([p for i,p in new.values()])
        self.reps=reps
        return ["diagram",layers]
    def refine(self,f,x,rule):
        current=0
        actual=f(x)
        for k,row in enumerate(rule[1][:-1],1):
            current=row[current][(x>>(k-1))&1]
            suffix=x&~((1<<k)-1)
            if f(self.reps[k][current]|suffix)!=actual:
                assert suffix not in self.tests[k]
                self.tests[k].append(suffix)
                return
        raise AssertionError("indistinguishable counterexample")

class SensorTree(Tree):
    def __init__(self,ask,panel):
        self.read=ask
        self.panel=panel
        super().__init__(lambda w:tuple(ask(w,x)for x in panel))
    def route(self,w):
        node=0
        while node>=0:
            s,paths=self.nodes[node]
            x=self.ask(w)if node==0 else self.read(w+s[0],s[1])
            if x not in paths:return self.leaf(node,x,w)
            node=paths[x]
        return -node-1
    def separate(self,edges,w,x):
        states=[0]
        for a in w:states.append(edges[states[-1]][a])
        lo,hi=0,len(w)
        left=self.read(w,x)
        right=self.read(self.reps[states[-1]],x)
        assert left!=right
        while hi-lo>1:
            mid=(lo+hi)//2
            y=self.read(self.reps[states[mid]]+w[mid:],x)
            if y!=left:hi,right=mid,y
            else:lo=mid
        new=self.reps[states[lo]]+(w[lo],)
        old=states[hi]
        assert self.route(new)==old
        for test,children in self.nodes:
            for a,j in children.items():
                if j==-old-1:
                    children[a]=len(self.nodes)
                    self.nodes.append(((w[hi:],x),{right:j}))
                    self.leaf(len(self.nodes)-1,left,new)
                    self.splits.append([new,self.reps[old],w[hi:],x,left,right])
                    return
        raise AssertionError("lost representative")

class Session:
    def __init__(self,probe,budget,seed,arm):
        self.log={}
        self.n=0
        self.steps=0
        self.rng=random.Random(seed)
        self.budget=budget
        self.probe=probe
        self.arm=arm
        self.axes={}
        self.diagrams={}
        self.stats=Counter()
        self.witness=[]
        self.challenges=[]
        self.limit=4
        self.default=["local",[],[0]]
        self.model=dict(edges=[[0]*4],rules=[self.default])
    def ask(self,w,x):
        cache=self.log.setdefault(w,{})
        if x not in cache:
            if self.n>=self.budget:raise Empty
            value=self.probe(w,x)
            if type(value)is not int or value not in (0,1):raise ValueError("binary measurement required")
            cache[x]=value
            self.n+=1
            self.steps+=len(w)+1
        return cache[x]
    def lookup(self,w):
        axes=self.axes.setdefault(w,[])
        if w in self.diagrams:return self.diagrams[w].build(lambda x:self.ask(w,x))
        cells=[0]*(1<<len(axes))
        for i in range(len(cells)):
            x=sum(1<<j for k,j in enumerate(axes)if i>>k&1)
            cells[i]=self.ask(w,x)
        return ["local",axes.copy(),cells]
    def repair(self,w,x,rule):
        f=lambda v:self.ask(w,v)
        if w in self.diagrams:
            self.diagrams[w].refine(f,x,rule)
            self.stats["new_classes"]+=1
            return
        axes=self.axes[w]
        if len(axes)>=self.limit or self.arm=='diagram':
            if self.arm=="limited":return
            self.diagrams[w]=Diagram()
            self.stats["expanded"]+=1
            return
        v=x&sum(1<<j for j in axes)
        if self.arm=="passive":
            # Use only existing passive observations to choose a provisional support.
            data=self.log[w]
            opts=identify([(list(data),list(data.values()))])[0]
            if opts:
                self.axes[w]=list(opts[0])
            else:self.diagrams[w]=Diagram()
            return
        # The old support estimator proposes tests. A proposed axis must
        # actually change the answer before entering the shared model.
        data=self.log[w]
        xs=list(data)[:48]
        opts=identify([(xs,[data[u]for u in xs])])[0]if len(axes)<4 else []
        votes=Counter(j for opt in opts for j in opt if (x^v)>>j&1)
        at=x
        if votes:
            top=votes.most_common(1)[0][0]
            if f(x^(1<<top))!=f(x):
                bit=top
                self.stats["support_hit"]+=1
            else:bit,at=seek(self.ask,w,x,v)
        else:bit,at=seek(self.ask,w,x,v)
        axes.append(bit)
        self.witness.append([w,at,bit])
        self.stats["axes"]+=1
    def build(self):
        if self.arm=="structural":
            reps=[()]+[(a,)for a in range(4)]
            edges=[list(range(1,5)) for _ in reps]
        else:
            edges=self.tree.build()["edges"]
            reps=self.tree.reps
        self.reps=reps.copy()
        rules=[self.lookup(w)for w in reps]
        self.model=dict(edges=edges,rules=rules)
    def discriminate(self,w):
        # Competing explanations of the output after this history. A state can
        # share a previous rule or project/invert a coordinate. Exclude every
        # explanation inconsistent with the evidence at this exact history.
        seen=self.log.get(w,{})
        if len(seen)>12:return None
        pool=self.model["rules"]+[["local",[i],[b,1-b]]for i in range(12)for b in (0,1)]
        feasible=[r for r in pool if all(output(r,x)==v for x,v in seen.items())]
        if len(feasible)<2:return None
        best=0
        test=None
        for x in self.rng.sample(range(SIZE),12):
            if x in seen:continue
            ones=sum(output(r,x)for r in feasible)
            score=min(ones,len(feasible)-ones)
            if score>best:
                best=score
                test=(x,ones,len(feasible))
        if test:
            self.challenges.append([w,*test])
            return test[0]
    def candidate(self):
        w=self.rng.choice(self.reps)
        if self.arm in ('joint','reuse','wide','novote') and self.rng.random()<.40:
            w+=(self.rng.randrange(4),)
            x=self.discriminate(w)
            if x is not None:return w,x
        if self.rng.random()<.70:w+=tuple(self.rng.choices(range(4),k=self.rng.randint(1,12)))
        x=self.rng.randrange(SIZE)
        return w,x
    def find(self):
        for w,values in self.log.items():
            i=0
            for a in w:i=self.model["edges"][i][a]
            rule=self.model["rules"][i]
            for x,y in values.items():
                if output(rule,x)!=y and (w,x)not in self.skip:return w,x
    def train(self):
        self.skip=set()
        self.versions=[]
        self.tree=SensorTree(self.ask,[0]+(self.rng.sample(range(1,SIZE),7)if self.arm in ('panel','temporal')else []))
        try:
            self.build()
            self.versions.append([self.n,self.steps,self.model])
            check=True
            while self.n<self.budget:
                fault=self.find()if check else None
                if fault is None:
                    check=False
                    w,x=self.candidate()
                    if self.ask(w,x)==run(self.model,w,x)or (w,x)in self.skip:continue
                else:w,x=fault
                i=0
                for a in w:i=self.model["edges"][i][a]
                rep=self.reps[i]
                if self.ask(rep,x)!=self.ask(w,x):
                    if self.arm=="structural":
                        self.skip.add((w,x))
                        check=False
                        continue
                    self.tree.separate(self.model["edges"],w,x)
                    self.stats["temporal"]+=1
                else:
                    if self.arm=='limited' and len(self.axes.get(rep,[]))>=4:
                        self.skip.add((w,x))
                        check=False
                        continue
                    if self.arm=="temporal":
                        self.skip.add((w,x))
                        check=False
                        continue
                    self.repair(rep,x,self.model["rules"][i])
                self.build()
                if self.model==self.versions[-1][2]:self.skip.add((w,x))
                else:self.versions.append([self.n,self.steps,self.model])
                check=True
        except Empty:pass
        return self.model
