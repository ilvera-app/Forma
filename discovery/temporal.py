"""Distinguish histories by probing possible futures. Receives only a reset and terminal sensor."""
from collections import Counter
import random

A=range(4)
class Empty(Exception):pass

def simulate(machine,w):
    i=0
    for a in w:i=machine["edges"][i][a]
    return machine["sensors"][i]

class Tree:
    def __init__(self,ask):
        self.ask=ask
        self.nodes=[((),{})]
        self.reps=[]
        self.splits=[]
        self.route(())
    def leaf(self,node,x,w):
        i=len(self.reps)
        self.nodes[node][1][x]=-i-1
        self.reps.append(w)
        return i
    def route(self,w):
        node=0
        while node>=0:
            s,paths=self.nodes[node]
            x=self.ask(w+s)
            if x not in paths:return self.leaf(node,x,w)
            node=paths[x]
        return -node-1
    def build(self):
        edges=[]
        for w in self.reps:
            edges.append([self.route(w+(a,))for a in A])
        return dict(edges=edges,sensors=[self.ask(w)for w in self.reps])
    def refine(self,m,w):
        # Replace progressively more of the real history by its proposed representative.
        # The endpoints disagree. Bisect to find a single incorrect substitution.
        states=[0]
        for a in w:states.append(m["edges"][states[-1]][a])
        lo,hi=0,len(w)
        left=self.ask(w)
        right=m["sensors"][states[-1]]
        assert left!=right
        while hi-lo>1:
            mid=(lo+hi)//2
            y=self.ask(self.reps[states[mid]]+w[mid:])
            if y!=left:hi,right=mid,y
            else:lo=mid
        new=self.reps[states[lo]]+(w[lo],)
        old=states[hi]
        suffix=w[hi:]
        assert suffix and self.route(new)==old
        for j,(_,children)in enumerate(self.nodes):
            for x,child in children.items():
                if child==-old-1:
                    children[x]=len(self.nodes)
                    self.nodes.append((suffix,{right:child}))
                    self.leaf(len(self.nodes)-1,left,new)
                    self.splits.append((w,new,self.reps[old],suffix,left,right))
                    return
        raise AssertionError("unreachable leaf")

def explore(probe,budget,seed,bank=(),incident=(),uniform=False):
    rng=random.Random(seed)
    log={}
    def ask(w):
        if w not in log:
            if len(log)>=budget:raise Empty
            log[w]=probe(w)
        return log[w]
    tree=Tree(ask)
    model=tree.build()
    history=[]
    pending=list(incident)
    if bank:pending+=list(bank)
    schedule=[]
    attempts=0
    check=True
    versions=[(len(log),model,sum(map(len,log)))]
    try:
        while len(log)<budget:
            # Search paid evidence first. A new distinction can invalidate old predictions.
            fault=next((x for x,y in log.items()if simulate(model,x)!=y),None) if check else None
            check=False
            if fault is None:
                if not schedule:
                    # Cover paths that leave a known state, return after a few actions,
                    # and end with an experiment that has exposed a difference before.
                    tests=[s for s,_ in tree.nodes]
                    schedule=[]
                    for _ in range(60):
                        if uniform or rng.random()<.30:
                            v=tuple(rng.choices(A,k=rng.randint(2,32)))
                        else:
                            v=rng.choice(tree.reps)+tuple(rng.choices(A,k=rng.randint(2,6)))+rng.choice(tests)
                        schedule.append(v)
                while pending and pending[0]in log:pending.pop(0)
                v=pending.pop(0)if pending else schedule.pop()
                attempts+=1
                if attempts>budget*30:raise RuntimeError("no progress")
                if ask(v)==simulate(model,v):continue
                fault=v
            before=len(log)
            tree.refine(model,fault)
            update=tree.build()
            model=update
            check=True
            versions.append((len(log),model,sum(map(len,log))))
            history.append((len(log),len(model["edges"]),before))
            schedule=[]
    except Empty:pass
    valid=[(w,y)for w,y in log.items()if simulate(model,w)!=y]
    return dict(model=model,versions=versions,log=list(log.items()),history=history,splits=tree.splits[:len(history)],
                errors=len(valid),steps=sum(map(len,log)),representatives=tree.reps[:len(model["edges"])])

def retain(memory,result):
    # A reusable experiment gets credit for disproving a prior explanation.
    # No answer or transition is transferred. Decay stale tests, cap at 48.
    score=Counter({w:.70*v for w,v in memory.items()})
    for w,new,old,suffix,_,_ in result["splits"]:
        for v,weight in [(w,1),(new+suffix,1),(old+suffix,.25),(suffix,.25)]:
            if v:score[v]+=weight
    return dict(score.most_common(48))
