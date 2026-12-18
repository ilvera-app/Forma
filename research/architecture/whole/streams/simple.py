"""What can be done without inventing longer-lived state?"""
from machine import Machine,minimize
from collections import deque
from itertools import product

def explore(start,follow,accept):
    states=[start]
    index={start:0}
    outcomes=[]
    graph=[]
    for q in states:
        outcomes.append(bool(accept(q)))
        row=[]
        for i in range(256):
            v=follow(q,i)
            if v not in index:
                index[v]=len(states)
                states.append(v)
            row.append(index[v])
        graph.append(tuple(row))
    return minimize(Machine(tuple(outcomes),tuple(graph)))

def controls(single,matrix,empty):
    mask=lambda x:sum(int(v)<<j for j,v in enumerate(x))
    valid=mask(single)
    pair=[mask(r)for r in matrix]
    contains=lambda x,i:bool(x&(1<<i))
    byte=explore(True,lambda state,i:state and single[i],lambda q:q)
    lookup=explore((empty,0,0),
            lambda q,i:(single[i],pair[i],1)if q[2]==0 else (contains(q[1],i),0,2)if q[2]==1 else (False,0,2),lambda q:q[0])
    def change(q,i):
        ok,continuation=q
        return (ok and contains(valid,i)or contains(continuation,i)),pair[i]if ok else 0
    blocks=explore((True,0),change,lambda q:q[0])
    return dict(single=byte,lookup=lookup,blocks=blocks)
