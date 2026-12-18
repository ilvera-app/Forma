"""Independent finite relation measurements. Reference uses sets and explicit path traversal."""
import random
from itertools import product


def inputs(n,count,seed):
    r=random.Random(seed)
    result=[]
    for j in range(count):
        p=r.choice([.08,.12,.17,.23,.31,.43,.58,.75])
        edges={(a,b) for a,b in product(range(n),repeat=2) if r.random()<p}
        if j%7==0:edges={(a,b)for a,b in edges if a<b}
        if j%11==1:
            order=r.sample(range(n),n)
            edges=set(zip(order,order[1:]))
        if j%5==2:edges={(a,b)for a,b in edges if a!=b}
        result.append(sum(1<<(i*n+j)for i,j in edges))
    return result


def decode(x,n):return {(a,b) for a,b in product(range(n),repeat=2) if x&(1<<(a*n+b))}


def encode(edges,n):return sum(1<<(i*n+j) for i,j in edges)


def paths(e,n):
    by_start=[[] for _ in range(n)]
    for a,b in e:by_start[a].append(b)
    result=set()
    for a in range(n):
        queue=by_start[a].copy()
        while queue:
            b=queue.pop()
            if (a,b) not in result:
                result.add((a,b))
                queue.extend(by_start[b])
    return result


def reverse(e):return {(b,a) for a,b in e}
def join(e,f):return {(a,d)for a,b in e for c,d in f if b==c}


def step(op,e,n):
    r=reverse(e)
    identity={(q,q) for q in range(n)}
    if op==0:return paths(e,n)
    if op==1:return e|r
    if op==2:return e&r
    if op==3:return e-r
    if op==4:return join(e,e)
    if op==5:return e-identity
    if op==6:return join(e,r)
    if op==7:return join(r,e)
    if op==8:return e^r
    if op==9:return e|identity
    if op==10:return e&identity
    if op==11:return paths(e,n)-e
    if op==12:return paths(e,n)&paths(r,n)
    if op==13:return join(e,e)-e
    if op==14:return join(join(e,e),e)
    if op==15:return e|join(e,e)
    if op==16:return r
    if op==17:return set(product(range(n),repeat=2))-e
    raise ValueError(op)


def measure(recipe,n,x):
    edges=decode(x,n)
    for op in recipe:edges=step(op,edges,n)
    return encode(edges,n)


def measure_all(recipe,n,examples):return [measure(recipe,n,x) for x in examples]
