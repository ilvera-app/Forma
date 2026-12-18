"""A compiled Boolean stream processor. No encoding names or character ranges."""
from __future__ import annotations
from dataclasses import dataclass
from collections import deque
from functools import cached_property
import heapq

@dataclass(frozen=True)
class Machine:
    accepting:tuple[bool,...]
    transition:tuple[tuple[int,...],...]
    def __post_init__(self):
        n=len(self.transition)
        if not n or n!=len(self.accepting):raise ValueError('missing states')
        if type(self.transition)is not tuple or type(self.accepting)is not tuple:raise TypeError('mutable machine')
        if not all(type(v)is bool for v in self.accepting):raise TypeError('outcomes')
        if not all(type(t)is tuple and len(t)==256 and all(type(x)is int and 0<=x<n for x in t)for t in self.transition):
            raise ValueError('incomplete transition')
    def __len__(self):return len(self.accepting)
    def advance(self,word,state=0):
        if type(word)is not bytes or type(state)is not int or not 0<=state<len(self):raise ValueError('invalid prefix or context')
        for k in word:state=self.transition[state][k]
        return state
    def accept(self,word):return self.accepting[self.advance(word)]
    def export(self):return dict(final=list(self.accepting),edges=[list(v)for v in self.transition])
    @classmethod
    def parse(cls,obj):
        if not isinstance(obj,dict) or set(obj)!=set(('final','edges')):raise ValueError('unexpected version')
        return cls(tuple(obj['final']),tuple(tuple(v)for v in obj['edges']))
    @cached_property
    def classes(self):
        names={};group=[]
        for i in range(256):
            v=tuple(t[i]for t in self.transition)
            group.append(names.setdefault(v,len(names)))
        return tuple(group)
    @cached_property
    def samples(self):
        best={}
        for i,g in enumerate(self.classes):best.setdefault(g,i)
        return tuple(best.values())
    @cached_property
    def minimal_words(self):
        paths={0:b''};q=deque([0])
        while q:
            i=q.popleft()
            for a in self.samples:
                j=self.transition[i][a]
                if j not in paths:
                    paths[j]=paths[i]+bytes([a])
                    q.append(j)
        return tuple(paths.get(i)for i in range(len(self)))
    @cached_property
    def completions(self):
        distance=[None]*len(self)
        incoming=[set()for _ in self.transition]
        q=deque()
        for i,row in enumerate(self.transition):
            if self.accepting[i]:distance[i]=0;q.append(i)
            for k in set(row):incoming[k].add(i)
        while q:
            j=q.popleft()
            for predecessor in incoming[j]:
                if distance[predecessor]is None:
                    distance[predecessor]=distance[j]+1
                    q.append(predecessor)
        words=[None]*len(self)
        for i in sorted(range(len(self)),key=lambda k:float('inf')if distance[k]is None else distance[k]):
            if distance[i]==0:words[i]=b''
            elif distance[i]is not None:
                letter=next(a for a,dest in enumerate(self.transition[i]) if distance[dest]==distance[i]-1)
                words[i]=bytes([letter])+words[self.transition[i][letter]]
        return tuple(words)
    def complete(self,prefix):
        return self.completions[self.advance(prefix)]

def difference(a:Machine,b:Machine,left=0,right=0):
    """Shortest lexicographic distinguishing input, or None after product closure."""
    if not (0<=left<len(a) and 0<=right<len(b)):raise ValueError('invalid pair')
    queue=deque([(left,right)])
    came={(left,right):None}
    while queue:
        pair=queue.popleft()
        i,j=pair
        if a.accepting[i]!=b.accepting[j]:
            word=[]
            while came[pair]is not None:
                pair,x=came[pair]
                word.append(x)
            return bytes(reversed(word))
        for x,t in enumerate(zip(a.transition[i],b.transition[j])):
            if t not in came:
                came[t]=(pair,x)
                queue.append(t)
    return None

def minimize(m:Machine):
    labels=list(map(int,m.accepting))
    for _ in range(len(m)+1):
        reps={}
        values=[]
        indexes=[]
        for i,row in enumerate(m.transition):
            key=m.accepting[i],tuple(labels[j]for j in row)
            if key not in reps:
                reps[key]=len(reps)
                indexes.append(i)
            values.append(reps[key])
        if values==labels:
            return Machine(tuple(m.accepting[j]for j in indexes),tuple(tuple(labels[v]for v in m.transition[j])for j in indexes))
        labels=values
    raise AssertionError('partition')
