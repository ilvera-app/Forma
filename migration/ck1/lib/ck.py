"""ck1/lib/ck.py: the STRONG CHECK driver (Python side). Used by the realiser before a candidate is accepted, by mkcases (fresh check), and by refute_known.py.
aim_rows: aimed input rows from the WHOLE MODULE (modlits) for the READ's parameter sorts.
strong:   one call to the server: table rows + aimed rows + rich 'any' domain + differential fuzzing against the REAL function."""
import os, sys, json, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import modlits, aimed
from sorts import ANYKEY, inkey

def kinds(ks):
    return [aimed.kind(k) for k in ks]

def any_idx(ks, sorts):
    """parameters that take 'any' / objects: the rich domain (Date, RegExp, instances, null-prototype, holes, typed arrays ...) is tried there"""
    r = []
    for i, k in enumerate(ks):
        t = sorts[i] if sorts and i < len(sorts) else None
        if k == ANYKEY or k == 'obj' or (isinstance(k, str) and k.startswith('U<') and 'fn' in k) or t == 'any' or (isinstance(t, dict) and 'rec' in t and not t['rec']): r.append(i)
    return r

def aim_rows(ks, rows_in, strs, nums, src='', cap=9000, seed=7):
    """aimed rows: (1) aimed.build with ALL module literals (strings, regex chars, whitespace kinds, unicode, numbers), (2) splices of module pieces into table strings,
    (3) the same with object fields read in the source, (4) numbers: all module numbers and char codes, one parameter at a time, other parameters from table rows"""
    R = random.Random(seed); out = []; seen = set()
    def add(x):
        k = json.dumps(x, sort_keys=True, default=str)
        if k not in seen and len(out) < cap: seen.add(k); out.append(x)
    S = [s for s in strs if len(s) <= 14]
    N = [n for n in nums if abs(n) < 1e15][:300]
    for x in aimed.build(ks, rows_in, S[:120], N[:120], cap=cap // 2): add(x)
    for x in aimed.objfield(ks, rows_in, src or ''): add(x)
    sidx = [i for i, k in enumerate(ks) if aimed.kind(k)[0]]
    base_s = []
    for r in rows_in[:12]:
        for i in sidx:
            if isinstance(r[i], str): base_s.append(r[i])
    sp = modlits.splices(S, base_s[:8], cap=900, seed=seed)
    for row in rows_in[:3]:
        for i in sidx:
            for v in sp[:1500]:
                x = list(row); x[i] = v; add(x)
    nidx = [i for i, k in enumerate(ks) if aimed.kind(k)[1]]
    for row in rows_in[:3]:
        for i in nidx:
            for v in N:
                x = list(row); x[i] = v; add(x)
    return out

def wirebad(bads, ks, ok_pred=None):
    """counterexamples that live inside the READ's sorts (plain wire rows): usable as new table rows"""
    r = []
    for b in bads:
        if b.get('rich'): continue
        try:
            if not all(inkey(_dec(v), k) for v, k in zip(b['in'], ks)): continue
        except Exception: continue
        r.append(b)
    return r

def _dec(v):
    import m16lib as L
    return L.dec(v)

def strong(srv, job, names, ks, cand, rows, S, N, src='', failmode=False, seed=77, budget=6000, aimed_rows=None, sorts=None):
    """returns the server answer: n, bad, bads[{in,real,cand,rich}], richN, realDistinct, candConst, candIdent, mustChange"""
    if aimed_rows is None: aimed_rows = aim_rows(ks, rows, S, N, src)
    aimed_rows = [x for x in aimed_rows if len(x) == len(names)]
    return srv.call('ckfuzz', repo=job['repo'], file=job['file'], name=job['name'], sorts=job.get('sorts_exact', job['sorts']), consts=[], names=names, cand=cand,
                    rows=rows[:60], aimed=aimed_rows, strs=[s for s in S if len(s) <= 24], nums=[x for x in N if abs(x) < 1e15][:200], anyIdx=any_idx(ks, sorts or job.get('sorts')),
                    failmode=failmode, seed=seed, budget=budget)
