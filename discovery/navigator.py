"""A verifier-driven planner. No simulator, distances or task family in this module."""
from collections import defaultdict,deque
from heapq import heappop,heappush
from forma.paths import require

def memory():
    return dict(edges=[],chunks=[])

def reverse(edges,goal):
    rev=defaultdict(list)
    for (s,a),t in edges.items():rev[t].append(s)
    dist={goal:0}
    todo=deque([goal])
    while todo:
        t=todo.popleft()
        for s in rev[t]:
            if s not in dist:
                dist[s]=dist[t]+1
                todo.append(s)
    return dist

def search(start,goal,k,seed,book,ask,budget,values=None,hierarchy=True):
    # All previous knowledge is advisory. Only current observations certify edges.
    known={(s,a):t for s,a,t in book["edges"]}
    checked={(s,a):t for s,a,t in seed}
    known.update(checked)
    distance=reverse(known,goal)
    chunks=defaultdict(list)
    for chunk in book["chunks"]:
        if all(known.get((s,a))==t for s,a,t in chunk):
            chunks[chunk[0][0]].append(chunk)
    parent={start:None}
    queue=[]
    calls=[]
    mismatch=reused=segments=0
    order={start:0}
    def add(s):
        order[s]=len(parent)
        if hierarchy:
            for chunk in chunks[s]:
                end=chunk[-1][-1]
                if end in distance and distance.get(s)==distance[end]+len(chunk):
                    heappush(queue,(-3,distance[end],-len(chunk),s,chunk[0][1],chunk))
        for a in range(k):
            edge=s,a
            t=known.get(edge)
            value=0 if values is None else -float(values[s,a])
            if t in distance:rank=(-2,distance[t],value)
            elif t is not None and t in parent:rank=(1,0,value)
            elif t is not None:rank=(-1,0,value)
            else:rank=(0,value,order[s])
            heappush(queue,(*rank,s,a,[]))
    add(start)
    expanded=set()
    while queue and goal not in parent:
        _,_,_,s,a,part=heappop(queue)
        if part:segments+=1
        for u,b,expected in part or [(s,a,None)]:
            edge=u,b
            if u not in parent or edge in expanded:break
            if edge not in checked:
                if len(calls)>=budget:break
                t=int(ask(u,b))
                calls.append([u,b,t])
                if edge in known:
                    reused+=1
                    mismatch+=int(t!=known[edge])
                checked[edge]=t
                known[edge]=t
            expanded.add(edge)
            t=checked[edge]
            if t not in parent:
                parent[t]=[u,b,t]
                add(t)
            if goal in parent or t!=expected:break
    path=None
    if goal in parent:
        path=[]
        cur=goal
        while cur!=start:
            path.append(parent[cur])
            cur=parent[cur][0]
        path.reverse()
    # Discard stale subsequences. Keep bounded, deduplicated route fragments.
    saved={}
    def remember(c):
        if all(known.get((u,b))==v for u,b,v in c):
            saved[(c[0][0],c[-1][-1],len(c))]=c
    for c in book["chunks"]:remember(c)
    for n in (2,4,8,16,32,64):
        for i in range(0,len(path or [])-n+1,n):remember(path[i:i+n])
    after=dict(edges=[[s,a,t] for (s,a),t in known.items()],chunks=list(saved.values())[-512:])
    return dict(path=path,calls=calls,reused=reused,mismatch=mismatch,segments=segments),after
