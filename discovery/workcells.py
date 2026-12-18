"""Independent reference behavior and exhaustive substitution checks. No learner imports."""
import itertools,random
from collections import deque
import numpy as np
from forma.paths import require
ALL=np.arange(4096,dtype=np.int32)
FAMILIES=["queue","policy","window","arithmetic","interlock","blind","constant","multiplex"]
def graph(initial,step,render):
    ids={initial:0}
    q=deque([initial])
    edges=[]
    values=[]
    while q:
        state=q.popleft()
        values.append(render(state))
        row=[]
        for a in range(4):
            t=step(state,a)
            if t not in ids:
                ids[t]=len(ids)
                q.append(t)
            row.append(ids[t])
        edges.append(row)
    return edges,np.array(values,dtype=np.int8)

def make(kind,seed):
    r=random.Random(seed)
    actions=r.sample(range(4),4)
    if kind in ("queue","window","arithmetic"):
        shift=r.randrange(2,7)
        index=r.sample(range(12),{"queue":2,"window":7,"arithmetic":6}[kind])
        def step(s,a):
            d=deque(s)
            j=actions[a]
            if j==0:d.rotate(1)
            if j==1:d.rotate(-shift)
            if j==2:d.reverse()
            if j==3:d.rotate(6)
            return tuple(d)
        def render(s):
            bits=[(ALL>>s[i])&1 for i in index]
            if kind=="queue":return bits[0]&(1-bits[1])
            if kind=="window":return sum(bits)%2
            return sum(bits)>=3
        return graph(tuple(range(12)),step,render)
    if kind=='constant':return [[0]*4],np.zeros((1,4096),dtype=np.int8)
    if kind=="blind":
        target=r.randrange(4096)
        word=tuple(r.choices(range(4),k=7))
        def step(s,a):
            t=s+(a,)
            while t and t!=word[:len(t)]:t=t[1:]
            return t
        return graph((),step,lambda s:(ALL==target)&(s==word))
    n=r.randint(6,10)
    edges=[[r.randrange(n)for _ in range(4)]for i in range(n)]
    for i in range(n):edges[i][actions[0]]=(i+1)%n
    values=[]
    for i in range(n):
        if kind=="policy":
            k=r.choice([2,3,4])
            gates=r.sample(range(12),k)
            t=np.array(r.choices([0,1],k=1<<k))
            v=t[sum(((ALL>>j)&1)<<p for p,j in enumerate(gates))]
        elif kind=="multiplex":
            gates=r.sample(range(12),6)
            a,b,c,d,e,f=[(ALL>>j)&1 for j in gates]
            v=np.where(a,np.where(b,c,d),np.where(e,f,c))
        elif kind=="interlock":
            # Multiple rare decisions reached from different histories.
            gate=r.sample(range(12),5)
            v=np.ones_like(ALL)
            for bit in gate:v&=int(r.getrandbits(1))^((ALL>>bit)&1)
        else:raise ValueError(kind)
        values.append(v)
    return edges,np.array(values,dtype=np.int8)

def readout(world,w,x):
    i=0
    for a in w:i=world[0][i][a]
    return int(world[1][i,x])

def evaluate(model):
    table=[]
    for rule in model["rules"]:
        if rule[0]=="local":
            sub=np.zeros_like(ALL)
            for j,pos in enumerate(rule[1]):sub+=((ALL>>pos)&1)<<j
            table.append(np.array(rule[2],dtype=np.int8)[sub])
        else:
            state=np.zeros_like(ALL)
            for j,row in enumerate(rule[1]):
                state=np.array(row)[state,(ALL>>j)&1]
            table.append(state)
    return model["edges"],np.stack(table)

def compare(world,other):
    visited={(0,0)}
    queue=deque([(0,0,())])
    while queue:
        i,j,w=queue.popleft()
        if not np.array_equal(world[1][i],other[1][j]):
            x=int(np.flatnonzero(world[1][i]!=other[1][j])[0])
            return [w,x,int(world[1][i,x]),int(other[1][j,x])]
        for a in range(4):
            pair=world[0][i][a],other[0][j][a]
            if pair not in visited:
                visited.add(pair)
                queue.append((*pair,w+(a,)))
    return None

def contract(world,seed):
    # Behavioral requirements at different inputs under one shared history.
    r=random.Random(seed+713)
    edges,values=world
    distance={0:0}
    for _ in range(len(edges)):
        for i in list(distance):
            for j in edges[i]:distance.setdefault(j,distance[i]+1)
    result=[]
    for _ in range(200):
        i=r.choice(list(distance))
        if distance[i]<2:continue
        pos=np.flatnonzero(values[i])
        neg=np.flatnonzero(1-values[i])
        if not len(pos)or not len(neg):continue
        xs=[int(r.choice(pos)),int(r.choice(neg)),*r.sample(range(4096),5)]
        match=np.all(values[:,xs]==values[i,xs],axis=1)
        best=min(distance[z]for z in distance if match[z])
        if best<2:continue
        result.append((list(zip(xs,values[i,xs].tolist())),best))
        if len(result)==6:break
    return result
