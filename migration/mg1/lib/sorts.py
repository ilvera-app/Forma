"""sorts.py (W1): M17 SUM sort + opaque members (fn cls map set big) + list-of-union. Real types -> canonical sort keys.
Sort keys: num str bool null absent fn cls map set big | L<k> | R{f:k,..} | U<k1|k2|..> (sorted members, no nested U). 'any' = U of the 13 shapes of the reader's any sort.
Unsupported: inst, deep types. A union member that is unsupported (inst) is dropped (rows needing it are dropped)."""
import json
OPQ = ['big', 'cls', 'fn', 'map', 'set']
class Unsup(Exception): pass
ANY_MEMBERS = ['absent', 'bool', 'null', 'num', 'str', 'L<num>', 'L<str>', 'R{a:num,b:str}'] + OPQ
ANYKEY = 'U<' + '|'.join(sorted(ANY_MEMBERS)) + '>'
UMEM = {}      # union key -> list of member keys
UMEM[ANYKEY] = sorted(ANY_MEMBERS)
def sk(t, depth=0):
    if depth > 4: raise Unsup('deep')
    if isinstance(t, str):
        if t in ('num', 'str', 'bool', 'null', 'absent') or t in OPQ: return t
        if t == 'any' or t == 'unknown': return ANYKEY
        raise Unsup(t)
    if 'list' in t:
        return 'L<' + sk(t['list'], depth + 1) + '>'
    if 'rec' in t:
        if not t['rec']: return 'obj'     # W2: generic object (any string keys)
        return 'R{' + ','.join(f + ':' + sk(u, depth + 1) for f, u in t['rec']) + '}'
    if 'union' in t:
        ms = set()
        for u in t['union']:
            try: k = sk(u, depth + 1)
            except Unsup: continue
            if k == 'obj': continue      # W2: an object member inside a union is dropped as in W1 (keeps the shared ANY sort)
            if k.startswith('U<'):
                for m in UMEM[k]: ms.add(m)
            else: ms.add(k)
        if not ms: raise Unsup('empty union')
        if len(ms) == 1: return next(iter(ms))
        if ms <= set(ANY_MEMBERS): return ANYKEY      # W1: every union of the reader's shapes is canonical ANY (a program over the bigger sort is also right on the smaller one)
        k = 'U<' + '|'.join(sorted(ms)) + '>'; UMEM[k] = sorted(ms); return k
    raise Unsup('type')
import functools
@functools.lru_cache(maxsize=None)
def fieldsof(rk):
    body = rk[2:-1]; out = []; depth = 0; cur = ''
    for ch in body:
        if ch in '<{': depth += 1
        if ch in '>}': depth -= 1
        if ch == ',' and depth == 0: out.append(cur); cur = ''
        else: cur += ch
    if cur: out.append(cur)
    return [tuple(x.split(':', 1)) for x in out]
OPKEY = {'fn': ('$stub', '$fn'), 'cls': ('$cls',), 'map': ('$map',), 'set': ('$set',), 'big': ('$big',)}
def inkey(v, k):
    if k in UMEM: return any(inkey(v, m) for m in UMEM[k])
    if k == 'num': return isinstance(v, (int, float)) and not isinstance(v, bool) or (isinstance(v, dict) and '$num' in v)
    if k == 'str': return isinstance(v, str)
    if k == 'bool': return isinstance(v, bool)
    if k == 'null': return isinstance(v, dict) and '$null' in v
    if k == 'absent': return isinstance(v, dict) and '$absent' in v
    if k == 'obj': return isinstance(v, dict) and '$rec' in v
    if k in OPKEY: return isinstance(v, dict) and any(x in v for x in OPKEY[k])
    if k.startswith('L<'): e = k[2:-1]; return isinstance(v, list) and all(inkey(x, e) for x in v)
    if k.startswith('R{'):
        if not (isinstance(v, dict) and '$rec' in v): return False
        fs = fieldsof(k); r = v['$rec']
        return set(r.keys()) == set(f for f, _ in fs) and all(inkey(r[f], u) for f, u in fs)
    return False
def tagof(v):
    if isinstance(v, bool): return 'bool'
    if isinstance(v, (int, float)): return 'num'
    if isinstance(v, str): return 'str'
    if isinstance(v, list): return 'list'
    if isinstance(v, dict):
        if '$num' in v: return 'num'
        if '$null' in v: return 'null'
        if '$absent' in v: return 'absent'
        if '$rec' in v: return 'rec'
        if '$fail' in v: return 'fail'
        for k, ks in OPKEY.items():
            if any(x in v for x in ks): return k
    return 'other'

def isfail(v): return isinstance(v, dict) and '$fail' in v
def inkey_out(v, k): return isfail(v) or inkey(v, k)     # W2: failure (throws) is an output class of every sort
