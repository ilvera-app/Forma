"""Find common programs by traversing the product of the demonstrations' output positions."""
from . import discover as d
from .paths import key,canonical,require
import heapq,itertools,math
from collections import defaultdict,Counter

def assemble(rows,hits,attention=None,cap=d.ASSEMBLY):
    targets=tuple(y for x,y in rows)
    goal=tuple(map(len,targets))
    root=(0,)*len(goal)
    n=len(rows[0][0])
    states={root:[(0.,(),())]}
    pending=[(0,root)]
    edges=0
    while pending and edges<cap:
        _,offsets=heapq.heappop(pending)
        if offsets==goal:continue
        incoming=states[offsets]
        options=[]
        left=min(end-pos for end,pos in zip(goal,offsets))
        for size in range(1,left+1):
            lit=targets[0][offsets[0]:offsets[0]+size]
            if not all(y.startswith(lit,p)for y,p in zip(targets,offsets)):break
            charge=1.65+.27*len(lit)+.33*sum(ch.isalnum()for ch in lit)
            options.append((tuple(p+size for p in offsets),charge,(-1,lit),-1))
        for values,routes in hits.items():
            edges+=1
            if edges>cap:break
            if not all(y.startswith(v,p)for y,v,p in zip(targets,values,offsets)):continue
            nxt=tuple(p+len(v)for p,v in zip(offsets,values))
            for score,j,ops,h in routes[:6]:
                if attention:score-=max((attention.get(op[0],0)for op in ops),default=0)*3.1
                options.append((nxt,score,(j,ops),h))
        for nxt,price,term,h in options:
            if nxt not in states:
                states[nxt]=[]
                heapq.heappush(pending,(sum(nxt),nxt))
            bank=states[nxt]
            for total,path,origins in incoming:
                if len(path)>=16 or term[0]<0 and path and path[-1][0]<0:continue
                if len(bank)>=8 and bank[-1][0]<=total+price:break
                bank.append((total+price,path+(term,),origins+(h,)))
                bank.sort(key=lambda t:t[0])
                del bank[8:]
    results=[]
    for score,path,origins in states.get(goal,[]):
        if not path:path=((-1,""),)
        require(all(d.execute(path,x)==y for x,y in rows),"Invalid path")
        results.append(dict(source=d.source(n,path),score=score,parts=path,
            macros=[h for h in origins if h>=0],fragments=sum(i>=0 for i,p in path),
            steps=sum(len(p)for i,p in path if i>=0)))
    return results,dict(tests=min(edges,cap),states=len(states),capped=edges>=cap)

def single(rows,hits):
    target=tuple(y for x,y in rows)
    choices=hits.get(target,[])
    if not choices:return None
    _,j,ops,_=choices[0]
    return d.source(len(rows[0][0]),[(j,ops)])

def question(ranked,calls):
    if not calls:return None
    if not ranked:
        # A hole in the language may persist after another example. Request evidence once.
        return 0
    def uncertainty(x):
        weights=Counter()
        for r in ranked:
            effect=d.execute(r["parts"],x)
            weights[effect]+=math.exp(ranked[0]["score"]-r["score"])
        p=sum(weights.values())
        return 1.-sum((w/p)**2 for w in weights.values())
    scores=list(map(uncertainty,calls))
    if max(scores)<1.e-6:return None
    return scores.index(max(scores))

def predict(rows,library=(),budget=d.BUDGET,attention=None):
    rows=sorted(rows,key=canonical)
    hits,work=d.grow(rows,library,budget,attention)
    ranked,stats=assemble(rows,hits,attention)
    return dict(ranked=ranked,single=single(rows,hits),**work,**stats)

def decide(rows,library,requests=(),budget=d.BUDGET):
    result=predict(rows,library,budget)
    ranked=result["ranked"]
    i=question(ranked,requests)
    status="no program"if not ranked else ("disagreement"if i is not None else "unverified")
    return dict(result,query=i,status=status)

def correct(original,rows,observation,library,budget=d.BUDGET):
    x,y=observation
    prior=original["ranked"]
    survivors=[r for r in prior if d.execute(r["parts"],x)==y]
    if survivors:return dict(chosen=survivors[0],added=0,mode="retained"if survivors[0]==prior[0]else "revised")
    if not prior:return dict(chosen=None,added=0,mode="insufficient")
    result=predict(rows+[[x,y]],library,budget)
    return dict(chosen=next(iter(result["ranked"]),None),added=result["attempts"],
                mode="rediscovered"if result["ranked"]else "insufficient")
