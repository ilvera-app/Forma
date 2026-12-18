"""Learn order-invariant relational primitives. A token is a transducer, not a named predicate.
Symbols are the two observed incident bits at a possible intermediate vertex.
"""
from itertools import product
from functools import lru_cache
from collections import Counter
import numpy as np
from .paths import require,key


def canonical_machine(columns):
    n=len(columns[0])
    order=[0]
    index={0:0}
    for v in order:
        for col in columns:
            x=col[v]
            if x not in index:
                index[x]=len(order)
                order.append(x)
    if len(order)!=n:return None,None
    return tuple(tuple(index[col[v]] for col in columns) for v in order),order


def commutes(cols):
    return all(a[b[i]]==b[a[i]] for a in cols for b in cols for i in range(len(a)))


@lru_cache(maxsize=3)
def seeds(n):
    maps=list(product(range(n),repeat=n))
    neighbors=[{j for j,t in enumerate(maps) if all(t[q]==s[t[i]] for i,q in enumerate(s))}for s in maps]
    def choose(path,options):
        if len(path)==4:
            table,_=canonical_machine([maps[j]for j in path])
            if table:yield table
            return
        for j in sorted(options):
            yield from choose(path+[j],options&neighbors[j])
    return tuple(dict.fromkeys(choose([],set(range(len(maps))))))


def refine(parent):
    """Split one old state. Retain the old computation as a projection of every admitted child."""
    n=len(parent)
    oldcols=list(zip(*parent))
    classes=list(dict.fromkeys(oldcols))
    for split in range(n):
        forget=tuple(range(n))+(split,)
        choices=[]
        for col in classes:
            if col==tuple(range(n)):
                choices.append([tuple(range(n+1))])
            else:
                possible=[(split,n) if col[q]==split else (col[q],) for q in forget]
                choices.append(list(product(*possible)))
        for pick in product(*choices):
            cols=[pick[classes.index(c)] for c in oldcols]
            if not commutes(cols):continue
            table,order=canonical_machine(cols)
            if table:
                projection=tuple(forget[q] for q in order)
                require(all(projection[table[q][j]]==parent[projection[q]][j] for q in range(n+1)
                            for j in range(4)),"Lost parent behavior")
                yield table,projection


def inputs(n,xs):
    return np.array([[(x>>i)&1 for i in range(n*n)]for x in xs],dtype=np.uint8).reshape((-1,n,n))


def unpack(a):
    return [int.from_bytes(row.tobytes(),"little")for row in np.packbits(a.reshape(len(a),-1),axis=1,bitorder="little")]


def examples(batches):
    """Return unique symbol multisets with their measured classifications."""
    evidence={}
    for n,pairs in batches:
        x=inputs(n,[a for a,_ in pairs])
        labels=inputs(n,[b for _,b in pairs])
        rows=x.sum(axis=2,dtype=np.int32)[:,:,None]
        cols=x.sum(axis=1,dtype=np.int32)[:,None,:]
        both=(x@x).astype(np.int32)
        for a,b,c,y in zip((n-rows-cols+both).flat,(rows-both).flat,(cols-both).flat,labels.flat):
            token=(int(a),int(b),int(c),n-int(a+b+c))
            if token in evidence and evidence[token]!=int(y):return None
            evidence[token]=int(y)
    return evidence


def state(table,counts):
    q=0
    for letter,count in enumerate(counts):
        for _ in range(count):q=table[q][letter]
    return q


def fit(table,evidence):
    outputs=[None]*len(table)
    for word,y in evidence.items():
        q=state(table,word)
        if outputs[q] is not None and outputs[q]!=y:return None
        outputs[q]=y
    return tuple(outputs) if None not in outputs else None


def learn(batches,parents=(),*,allow_new=True):
    evidence=examples(batches)
    if not evidence:return None
    tested=set()
    def attempt(table,projection=None,parent=None):
        if table in tested:return
        tested.add(table)
        outputs=fit(table,evidence)
        if outputs is not None:
            code=dict(delta=table,output=outputs)
            return dict(code=code,id=key(code),projection=projection,parent=parent["id"] if parent else None,
                        generation=parent["generation"]+1 if parent else 1,
                        candidates=len(tested),constraints=len(evidence))
    for p in parents:
        table=tuple(map(tuple,p["code"]["delta"]))
        found=attempt(table)
        if found:
            if p["id"]==found["id"]:return p
            found.update(parent=p["id"],projection=tuple(range(len(table))),generation=p["generation"]+1)
            return found
    if allow_new:
        for n in (1,2,3):
            for table in seeds(n):
                found=attempt(table)
                if found:return found
    for p in sorted(parents,key=lambda t:len(t["code"]["delta"])):
        table=tuple(map(tuple,p["code"]["delta"]))
        if len(table)>=9:continue
        for machine,projection in refine(table):
            found=attempt(machine,projection,p)
            if found:return found
    return None


def execute(code,left,right):
    """Interpret a binary token on batches of adjacency matrices."""
    require(left.shape==right.shape and left.ndim==3 and left.shape[1]==left.shape[2],"Bad dimensions")
    delta=np.asarray(code["delta"],dtype=np.uint8)
    q=np.zeros(left.shape,dtype=np.uint8)
    for j in range(left.shape[1]):
        symbol=left[:,:,j,None]+2*right[:,None,j,:]
        q=delta[q,symbol]
    return np.asarray(code["output"],dtype=np.uint8)[q]


def validate(token,known):
    code=token["code"]
    table=code["delta"]
    require(key(code)==token["id"] and 1<=len(table)<=9 and all(len(row)==4 for row in table) and
        all(type(q)is int and 0<=q<len(table) for row in table for q in row)
        and len(code["output"])==len(table) and all(v in (0,1) for v in code["output"])
        and commutes(list(zip(*table))),"Invalid reduction")
    if token["parent"]:
        parent=known[token["parent"]]
        forget=token["projection"]
        require(forget[0]==0 and set(forget)==set(range(len(parent["code"]["delta"]))) and
            token["generation"]==parent["generation"]+1 and all(forget[table[q][j]]==
            parent["code"]["delta"][forget[q]][j] for q in range(len(table)) for j in range(4)),
            "Unsubstantiated refinement")
    else:require(token["generation"]==1,"Missing predecessor")
