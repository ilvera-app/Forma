"""Learn a nonverbal goal by asking about hypothetical variations of a single accepted outcome."""
import random
from .reason import N,SIZE,BITS

def infer(start,example,cost,rate,seed,strategy):
    # A hypothesis is composed of a terminal predicate, an invariant and a utility.
    base=rate(start,example)
    assert base is not None
    always=0
    fixed=SIZE-1
    prefer=0
    preferred=0
    rng=random.Random(seed)
    trace=[]
    def record():
        goal=[start,fixed,example&fixed,always,prefer,preferred,cost]
        trace.append(goal)
    record()
    def final(b):
        nonlocal fixed,prefer,preferred
        v=rate(start,example^b)
        if v is not None:
            fixed&=~b
            if v!=base:
                prefer|=b
                preferred|=((example^b)if v>base else example)&b
        record()
    def check(group):
        nonlocal always
        if not group:return
        mask=sum(group)
        bad=rate(start^mask,example)is None
        if bad and len(group)==1:always|=mask
        record()
        if bad and len(group)>1:
            mid=len(group)//2
            check(group[:mid])
            check(group[mid:])
    bits=list(map(int,BITS))
    rng.shuffle(bits)
    if strategy=="active":
        # Only coordinates that agree at both endpoints could have been preserved.
        check([b for b in bits if not (example^start)&b])
        for b in bits:
            if not b&always:final(b)
    elif strategy=="single":
        order=[(b,k)for b in bits for k in range(2)]
        rng.shuffle(order)
        for b,k in order:
            if k:check([b])
            else:final(b)
    else:raise ValueError(strategy)
    return trace
