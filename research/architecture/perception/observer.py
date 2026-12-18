"""Finite experiment. Only ask(mask) crosses the observation boundary."""
from functools import lru_cache

def partitions(i=0, groups=()):
    if i == 8:
        yield groups
        return
    yield from partitions(i+1, groups+(1<<i,))
    for j,g in enumerate(groups):
        yield from partitions(i+1, groups[:j]+(g | (1<<i),)+groups[j+1:])

H = list(partitions())
ALL = (1<<len(H))-1
def predict(h,x):
    return all((g & x) in (0,g) for g in h)

yes = [sum(1<<j for j,h in enumerate(H) if predict(h,x)) for x in range(128)]
def update(left,x,y):
    # A global bit flip preserves every equality.
    key = min(x,255-x)
    return left & (yes[key] if y else ~yes[key])

@lru_cache(None)
def split(left):
    n = left.bit_count()
    return min(range(1,128),key=lambda x:abs(n-2*(left & yes[x]).bit_count()))

def infer(ask,order=None):
    left = ALL
    log = []
    for i in range(16):
        x = split(left) if order is None else order[i]
        y = ask(x)
        left = update(left,x,y)
        log.append((x,y,left.bit_count()))
        if left.bit_count() <= 1:
            break
    return left,log

def decode(left):
    if left.bit_count()!=1:
        return None
    return H[left.bit_length()-1]
