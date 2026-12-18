"""PV4: dump every UNSAT answer that a PROVEN verdict depends on as SMT-LIB2, so cvc5 can re-check it (dualcheck.py).
Enabled by env DUAL=1. dual.CUR is set per function by rust_p2.prove_one. Each file = a complete problem (the asserts), expected unsat."""
import os, json, hashlib
CUR = [None]; CNT = {}
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data4', 'goals')
CAP = int(os.environ.get('DUAL_CAP', '4000'))
def on(): return os.environ.get('DUAL') == '1' and CUR[0] is not None
def dump(kind, asserts):
    if not on(): return
    from z3 import Solver
    d = os.path.join(ROOT, CUR[0]); os.makedirs(d, exist_ok=True)
    n = CNT.get((CUR[0], kind), 0)
    if n >= CAP: CNT[(CUR[0], 'overflow')] = CNT.get((CUR[0], 'overflow'), 0) + 1; return
    CNT[(CUR[0], kind)] = n + 1
    s = Solver(); s.add(*asserts)
    try: txt = s.to_smt2()
    except Exception as e: txt = '; to_smt2 failed %r\n' % (e,)
    h = hashlib.md5(txt.encode()).hexdigest()[:10]
    p = os.path.join(d, '%s_%s.smt2' % (kind, h))
    if not os.path.exists(p): open(p, 'w').write('(set-logic ALL)\n' + txt)
def start(tag):
    CUR[0] = tag
    d = os.path.join(ROOT, tag)
    if os.path.isdir(d):
        for f in os.listdir(d): os.remove(os.path.join(d, f))
    for k in [k for k in CNT if k[0] == tag]: del CNT[k]
def finish():
    tag = CUR[0]
    if tag is None: return {}
    out = {k[1]: v for k, v in CNT.items() if k[0] == tag}
    CUR[0] = None
    return out
