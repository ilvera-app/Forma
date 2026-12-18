"""Features available after the same anonymous prefix as the previous full solver."""
from itertools import product
from collections import Counter
import json
from functools import lru_cache

from . import factored_memory as fm
from .paths import require,sha,HOME

POLICY=HOME/"results/intuition/student.json"
PREFIX=tuple(x for n in range(5) for x in product(range(3),repeat=n))


def separate(data,cut,mode,driver=None):
    """A clique is a certified lower bound on the number of hidden names required.
    If the other memory is autonomous, equal driver states give equal context in all futures.
    Otherwise only identical visible input contexts entitle us to compare trajectories.
    """
    hist={}
    if driver:
        states={():0}
        for path in data:
            if path:
                p=path[:-1]
                states[path]=driver.answer[states[p],data[p],path[-1]]
    for x,y in data.items():
        limit=len(x)
        for i in range(limit):
            p=x[:i]
            if mode=="visible":
                t=(x[i:],tuple(data[x[:j]] for j in range(i,limit)))
            elif driver:t=(x[i:],states[p])
            else:t=x[i:]
            hist.setdefault(p,{})[t]=cut[y]
    result=[]
    for b in (0,1):
        pool=[row for x,row in hist.items() if cut[data[x]]==b]
        clique=[]
        for row in sorted(pool,key=len,reverse=True):
            if all(any(z.get(t,v)!=v for t,v in row.items()) for z in clique):clique.append(row)
        result.append(max(1,len(clique)))
    return tuple(result)


def describe(reader):
    obs={x:reader.responses[x] for x in PREFIX}
    ranked=fm.cuts(reader)
    vectors=[]
    for c in ranked:
        v=[]
        for b in (0,1):
            histories=[x for x in PREFIX if c[obs[x]]==b and len(x)<4]
            patterns=Counter(tuple(c[obs[x+(a,)]] for a in range(3)) for x in histories)
            v.extend([len(histories),len(patterns),sum(t==1 for t in patterns.values()),
                      max(patterns.values(),default=0),sum(t*t for t in patterns.values())])
            v+=sorted([sum(c[obs[x+(a,)]]!=b for x in histories) for a in range(3)])
            v+=sorted(len({tuple(c[obs[x+(a,)]] for a in range(3)) for x in histories if obs[x]==y})
                      for y in range(4) if c[y]==b)
        for mode in ("solo","visible"):
            lo=separate(obs,c,mode)
            v.extend([*lo,sum(lo)])
        vectors.append(v)
    # Include evidence about rival explanations, without using the display spelling as a feature.
    context=[len({tuple(obs[x+(a,)] for a in range(3)) for x in PREFIX if len(x)<4})]
    for j in range(len(vectors[0])):
        context.extend(sorted(v[j] for v in vectors))
    return ranked,[v+context+[i] for i,v in enumerate(vectors)]


@lru_cache(maxsize=1)
def load_policy():
    return json.loads(POLICY.read_bytes())


def vote(row,forest):
    scores=[0.0]*len(forest["labels"])
    for tree in forest["trees"]:
        node=tree[0]
        while len(node)==4:
            feature,threshold,left,right=node
            node=tree[left if row[feature]<=threshold else right]
        for j,value in enumerate(node[0]):scores[j]+=value
    return {name:v/len(forest["trees"]) for name,v in zip(forest["labels"],scores)}


def predict(reader):
    cuts,rows=describe(reader)
    model=load_policy()
    local=[vote(row,model["cuts"]) for row in rows]
    strategy=vote(sum(rows,[]),model["route"])
    return cuts,local,strategy
