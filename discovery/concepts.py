"""Factor recurring experiments into fixed context and variable slots."""
import itertools
from collections import deque
from .temporal import A,retain

def routes(m):
    q=deque([(0,())])
    seen={0}
    out={}
    while q:
        i,w=q.popleft()
        out.setdefault(m["sensors"][i],w)
        for a,j in enumerate(m["edges"][i]):
            if j not in seen:
                seen.add(j)
                q.append((j,w+(a,)))
    return {k:v for k,v in out.items()if v}

def generalize(old,new):
    if len(old)!=len(new):return None
    pattern=tuple(a if a==b else None for a,b in zip(old,new))
    if not 0<pattern.count(None)<=3 or pattern.count(None)>=len(pattern):return None
    return pattern

def expand(pattern):
    for assignment in itertools.product(A,repeat=pattern.count(None)):
        it=iter(assignment)
        yield tuple(next(it)if x is None else x for x in pattern)

class Archive:
    def __init__(self):
        self.memory={}
        self.records=[]
        self.patterns={}
    def update(self,res):
        self.memory=retain(self.memory,res)
        current=routes(res["model"])
        for y,w in current.items():
            for record in reversed(self.records):
                if y not in record:continue
                pattern=generalize(record[y],w)
                if pattern:
                    self.patterns[pattern]=self.patterns.get(pattern,0)+1
                    break
        if current:self.records=(self.records+[current])[-5:]
        self.patterns=dict(sorted(self.patterns.items(),key=lambda z:-z[1])[:12])
    def propose(self,mode):
        if mode in ("cold","uniform"):return []
        if mode=="replay":return list(self.memory)
        candidates={}
        if mode=='radius':
            for d in (1,2):
                for record in reversed(self.records):
                    for w in record.values():
                        for slots in itertools.combinations(range(len(w)),d):
                            p=tuple(None if j in slots else x for j,x in enumerate(w))
                            for v in expand(p):candidates[v]=None
            return list(candidates)[:400]
        if mode!="edits":
            for p in sorted(self.patterns,key=lambda x:(-self.patterns[x],x.count(None))):
                for w in expand(p):candidates[w]=None
        for record in reversed(self.records):
            for w in record.values():
                for j in range(len(w)):
                    for a in A:
                        v=w[:j]+(a,)+w[j+1:]
                        candidates[v]=None
        return list(candidates)[:64]+list(self.memory)[:16]

def compose(m,targets):
    # Shortest path through the product of predicted state and goal progress.
    q=deque([(0,0,())])
    seen={(0,0)}
    while q:
        i,k,w=q.popleft()
        if k==len(targets):return w
        for a,j in enumerate(m["edges"][i]):
            t=k+int(m["sensors"][j]==targets[k])
            if (j,t)not in seen:
                seen.add((j,t))
                q.append((j,t,w+(a,)))
    return None

class Compiler:
    """Lazy composition. Each repeated subword becomes one vector of successor states."""
    def __init__(self,m):
        self.m=m
        self.cache={(a,):tuple(r[a]for r in m["edges"])for a in A}
    def block(self,w):
        if w not in self.cache:
            j=len(w)//2
            left=self.block(w[:j])
            right=self.block(w[j:])
            self.cache[w]=tuple(right[x]for x in left)
        return self.cache[w]
