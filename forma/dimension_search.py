"""Synthesize a feature program and its terminal decision rule from counterexamples.
The only supplied relation operations are those of procedures.Board. The decoder's truth table
is inferred by grouping positions which are indistinguishable in the candidate representation.
"""
import time
from itertools import combinations
from . import procedure_memory as memory,procedures as p
from .paths import require


def partition(full,u,v):
    # Four anonymous regions relative to the two candidate dimensions.
    both=u&v
    return (full^(u|v),u^both,v^both,both)


def fit(full,target,u,v):
    table=0
    known=0
    for bit,group in enumerate(partition(full,u,v)):
        if not group:continue
        known|=1<<bit
        label=group&target
        if label:
            if label!=group:return None
            table|=1<<bit
    return (table,known)


def decode(board,code,x):
    if code[0]!="table":return board.execute(code,x)
    _,table,known,l,r=code
    u,v=board.execute(l,x),board.execute(r,x)
    if u is None or v is None:return None
    y=0
    for bit,region in enumerate(partition(board.full,u,v)):
        if region and not known&(1<<bit):return None
        if table&(1<<bit):y|=region
    return y


def execute(code,n,xs):
    if not code:return None
    board=p.Board(n,len(xs))
    y=decode(board,code,board.pack(xs))
    return None if y is None else board.unpack(y)


def search(n,pairs,*,mode="compose",limit=12000):
    """Expand intermediate programs, then try projections of two learned coordinates.
    A conflict under one coordinate triggers a search for a complementary one.
    """
    t=time.perf_counter_ns()
    model=memory.skills()
    lib=model["library"]
    chosen=list(range(len(lib)))
    if mode=="rank":
        gate=model["learned"]
        features=memory.descriptors(n,pairs,lib)
        chosen.sort(key=lambda i:-memory.value(gate["expression"],features[i]) if features[i] else 1e9)
    b=p.Board(n,len(pairs))
    x=b.pack([a for a,y in pairs])
    target=b.pack([y for a,y in pairs])
    base=[("t","x"),("not","x")]+[lib[i]for i in chosen]
    nodes={}
    layers=[]
    evaluations=0
    pairtests=0
    code=None
    def add(y,program):
        nonlocal evaluations,code
        evaluations+=1
        if y is not None and y not in nodes:
            nodes[y]=program
            layers[-1].append(y)
            if y==target:code=program
        if code or evaluations+pairtests>=limit:raise StopIteration
    def combine(left,right):
        nonlocal pairtests,code
        for u in left:
            for v in right:
                if u==v or (left is right and v<u):continue
                pairtests+=1
                learned=fit(b.full,target,u,v)
                if learned:
                    table,known=learned
                    code=("table",table,known,nodes[u],nodes[v])
                if code or evaluations+pairtests>=limit:raise StopIteration
    try:
        layers.append([])
        add(x,"x")
        add(b.unit,"i")
        for depth in range(1,5):
            layers.append([])
            for u in layers[depth-1]:
                for f in base:
                    add(b.execute(f,u),("call",nodes[u],f))
            if mode!="chain":
                for j in range(depth+1):
                    if j+depth<=3:combine(layers[j],layers[depth])
                if depth==3:combine(layers[2],layers[2])
    except StopIteration:pass
    if code:require(decode(b,code,x)==target,"Invalid learned program")
    return dict(program=code,tried=evaluations+pairtests,features=evaluations,distinct=len(nodes),
                pairtests=pairtests,elapsed=time.perf_counter_ns()-t)
