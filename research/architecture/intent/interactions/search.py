"""Discover minimal failures under a declared monotone removal model."""
from functools import lru_cache

def bits(mask):
    while mask:
        bit=mask & -mask
        yield bit
        mask ^= bit

def positions(mask):
    return [b.bit_length()-1 for b in bits(mask)]

class Stop(Exception):pass

def discover(size,fails,limit,linear=False,monotone=False,node_limit=100000):
    if size<1:raise ValueError(size)
    all_off=(1<<size)-1
    causes=[]
    calls=nodes=0

    @lru_cache(maxsize=1024)
    def test(off):
        nonlocal calls
        if calls>=limit:raise Stop('question limit')
        calls+=1
        result=fails(off)
        if result is None:raise Stop('missing observation')
        if type(result) is not bool:raise TypeError('expected a boolean or None')
        return result

    def shrink(off):
        # Keep the rest of the failing context present during every split.
        if linear:
            for bit in bits(off):
                if test(off^bit):off ^= bit
            return off
        stack=[(0,size)]
        while stack:
            lo,hi=stack.pop()
            block=off & (((1<<(hi-lo))-1)<<lo)
            if not block:continue
            if test(off^block):
                off ^= block
            elif hi-lo>1:
                mid=(lo+hi)//2
                stack.extend([(mid,hi),(lo,mid)])
        return off

    def uncovered():
        # A new minimal cause cannot contain a known one. Restore one
        # member of each known cause. Test every surviving maximal region.
        nonlocal nodes
        stack=[(0,all_off)]
        seen=set()
        while stack:
            i,off=stack.pop()
            nodes+=1
            if nodes>node_limit:raise Stop('coverage limit')
            if (i,off) in seen:continue
            seen.add((i,off))
            if i==len(causes):
                if test(off):return off
            elif off & causes[i] != causes[i]:
                stack.append((i+1,off))
            else:
                for bit in bits(causes[i]):stack.append((i+1,off^bit))
        return None

    reason='covered'
    try:
        if test(0):raise Stop('baseline failed')
        remaining=all_off
        while True:
            # First isolate disjoint causes cheaply. Then look for overlap.
            candidate=remaining if test(remaining) else uncovered()
            if candidate is None:break
            found=shrink(candidate)
            if not found or found in causes:raise Stop('inconsistent feedback')
            causes.append(found)
            remaining &= ~found
        if not monotone:reason='assumption unavailable'
    except Stop as e:
        reason=str(e)
    finally:
        test.cache_clear()
    return dict(causes=[positions(c) for c in causes],calls=calls,nodes=nodes,
                stop=reason,complete=reason=='covered',conditional_on_monotonicity=monotone)
