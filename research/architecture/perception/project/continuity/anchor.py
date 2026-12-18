"""Test-only independent witness. The parent fixes a request plan before each child runs."""
from verify import sha,encode
import random
def commitment(initial,ops):
    return sha(encode([sorted(initial.items()),ops]).encode())

def planned(revisions):
    state={i+1:(str(i%4),str(i%3)) for i in range(16)}
    initial=state.copy()
    ops=[]
    roots=[commitment(initial,ops)]
    for n,rev in enumerate(revisions):
        rng=random.Random(131226+n)
        limit=[1,2,3,5,9,25,2][n]
        for step in range(40):
            key=rng.randrange(16)+1
            value=tuple(str(rng.randrange(limit)) for _ in range(2))
            if step%7==0:value=state[key]
            if step%9==1:value=('Alpha & beta','<note>')
            state[key]=value
            ops.append([rev,key,*value])
            roots.append(commitment(initial,ops))
    return roots
