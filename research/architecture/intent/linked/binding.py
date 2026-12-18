"""Learn opaque field correspondence by intervening on supplied controls."""
import hashlib, json, random
from itertools import product


def signatures(n,seed):
    # The first write is the origin. A different nonzero bit string per
    # actuator makes the responses separable even with opaque column names.
    patterns = list(range(1, n+1))
    random.Random(seed).shuffle(patterns)
    yield [0]*n
    for bit in range(n.bit_length()):
        yield [(p >> bit) & 1 for p in patterns]


def bind(samples):
    if not samples:
        return {}
    first, obs = samples[0]
    result = {}
    for variable in first:
        change = [a.get(variable)!=first[variable] for a,_ in samples]
        if not any(change) or any(a.get(variable) is None for a,_ in samples):
            return {}
        candidates = [key for key in obs
                      if all(b.get(key) is not None for _,b in samples)
                      and [b[key]!=obs[key] for _,b in samples]==change]
        if len(candidates)!=1:
            return {}
        key, = candidates
        # A pattern alone is insufficient to learn a value transform.
        if any(a[variable]!=b[key] for a,b in samples):
            return {}
        result[variable]=key
    return result if len(set(result.values()))==len(first) else {}


def possible(code, card, mapping, record):
    """Range of acceptance over all completions of missing fields, no guessing."""
    same = []
    for key in ('file','body','reference','person','instant'):
        if key not in mapping or card.get(key) is None:
            return {False,True}
        v = record.get(mapping[key])
        same.append([True,False] if v is None else [v==card[key]])
    return {f and b and r and bool((code >> (int(not t)+2*int(not a))) & 1)
            for f,b,r,a,t in product(*same)}


def digest(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,allow_nan=False).encode()).hexdigest()


def inspect_window(code,card,mapping,rows):
    if (not code or not mapping or set(mapping)!=set(card) or
        len(set(mapping.values())) != len(mapping) or not rows):
        return None
    potential = {k:possible(code,card,mapping,r) for k,r in rows.items()}
    survivors = [k for k,states in potential.items() if True in states]
    if len(survivors)==1 and potential[survivors[0]]=={True}:
        return survivors[0]
    return None


def proposal(context, code, card, mapping, rows):
    if not all(context.get(key) for key in ('revision','project','request','user')):
        raise ValueError('incomplete provenance')
    return dict(observed=digest([context,code,card,mapping,rows]),
                candidate=inspect_window(code,card,mapping,rows),permission=None)


def current(record,*args):
    return record==proposal(*args)
