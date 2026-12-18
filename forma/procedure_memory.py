"""Learn a library of relation procedures and a context rule from counterfactual search costs."""
from functools import lru_cache
import random,time
from . import procedures as p
from .paths import HOME,read,require,key

ROOT=HOME/"results/procedures"
WEIGHTS=ROOT/"skills.json"


def descriptors(n,pairs,library):
    board=p.Board(n,len(pairs))
    x=board.pack([a for a,_ in pairs])
    y=board.pack([b for _,b in pairs])
    ones=board.full.bit_count()
    def features(z,w):
        def dist(a,b):return (a^b).bit_count()/ones
        def frac(a,b):return (a&b).bit_count()/max(1,a.bit_count())
        return [dist(z,y),dist(z,x),dist(y,x),frac(z,y),frac(y,z),frac(z,x),frac(x,z),
            frac(x,y),frac(y,x),dist(board.transpose(z),y),dist(z,board.transpose(z)),
            dist(w,y),dist(w,x),dist(w,z),z.bit_count()/ones,w.bit_count()/ones,
            (board.unit&z).bit_count()/board.unit.bit_count(),(board.unit&y).bit_count()/board.unit.bit_count()]
    rows=[]
    for skill in library:
        a=board.execute(skill,x)
        b=board.execute(skill,y)
        if a is None or b is None:rows.append(None)
        else:rows.append(features(a,b)+[p.size(skill)/10,p.loops(skill),1.])
    return rows


def value(program,features):
    if isinstance(program,int):return features[program]
    op,l,r=program
    a,b=value(l,features),value(r,features)
    if op=="+":return a+b
    if op=="-":return a-b
    if op=="*":return a*b
    if op=="min":return min(a,b)
    if op=="max":return max(a,b)
    raise ValueError(op)


@lru_cache(maxsize=1)
def skills():return read(WEIGHTS)


def solve(n,pairs,mode="learned",limit=12000):
    t=time.perf_counter_ns()
    model=skills()
    lib=model["library"]
    if mode=="always":chosen=list(range(len(lib)))
    elif mode in ("learned","shuffle"):
        rows=descriptors(n,pairs,lib)
        gate=model[mode]
        scores=[value(gate["expression"],row) if row is not None else -1e20 for row in rows]
        chosen=sorted((j for j,s in enumerate(scores) if s>gate["threshold"]),key=lambda j:-scores[j])[:gate["capacity"]]
    else:
        require(mode in ("scratch","straight"),"Unknown mode")
        chosen=[]
    k=p.search(n,pairs,[lib[j] for j in chosen],limit=limit,allow_loop=mode!="straight")
    k.update(selected=chosen,elapsed=time.perf_counter_ns()-t)
    return k
