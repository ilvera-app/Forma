"""Learn a search ordering from the cost of reaching practice goals.
Search, features, verification and memory update are engineered. No optimal path teacher."""
from .navigator import reverse,memory
from heapq import heappush,heappop
from collections import defaultdict

def explore(start,goal,k,seed,book,ask,budget,values,weights):
    w0,w1,w2,w3,w4,w5,w6,w7=weights
    known={(s,a):t for s,a,t in book["edges"]}
    checked={(s,a):t for s,a,t in seed}
    known.update(checked)
    dist=reverse(known,goal)
    graph=defaultdict(set)
    for (s,a),t in known.items():graph[s].add(t)
    parent={start:None}
    queue=[]
    calls=[]
    mismatch=reused=0
    def add(s,depth):
        for a in range(k):
            edge=s,a
            t=known.get(edge)
            # Counts of neighbors reachable locally without immediately cycling.
            fan=0 if t is None else len(graph[t]-{s,t})
            score=(w0*float(values[s,a])+w1*depth+w2*(t is not None)
                    +w3*(t in parent)+w4*fan+w5*(edge in checked)
                    +w6*(t in dist)+w7*dist.get(t,0))
            heappush(queue,(-score,len(parent),s,a,depth))
    add(start,0)
    while queue and goal not in parent:
        _,_,s,a,d=heappop(queue)
        edge=s,a
        if edge in checked:t=checked[edge]
        else:
            if len(calls)>=budget:continue
            t=int(ask(s,a))
            calls.append([s,a,t])
            if edge in known:
                reused+=1
                mismatch+=int(t!=known[edge])
            known[edge]=t
        if t not in parent:
            parent[t]=[s,a,t]
            add(t,d+1)
    path=None
    if goal in parent:
        path=[]
        cur=goal
        while cur!=start:
            path.append(parent[cur])
            cur=parent[cur][0]
        path.reverse()
    after=dict(edges=[[s,a,t] for (s,a),t in known.items()],chunks=[])
    return dict(path=path,calls=calls,reused=reused,mismatch=mismatch,segments=0),after
