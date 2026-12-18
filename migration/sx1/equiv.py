"""Equivalence of two symbolic runs (paths + cuts) with z3, witness extraction, UF listing."""
import time
from sem import *
from engine import run_function, snap_eq, Unsupported, heap_id


def dyn_params(n):
    return [Const('p%d' % i, JV) for i in range(n)]


def typed_params(types):
    out = []
    for i, t in enumerate(types):
        if t == 'num': out.append(JV.num(Const('p%d' % i, F64)))
        elif t == 'str': out.append(JV.str(Const('p%d' % i, SEQ)))
        elif t == 'bool': out.append(JV.bool(Const('p%d' % i, BoolSort())))
        else: raise Unsupported('param type ' + t)
    return out


def base_consts(params):
    """the z3 constants behind the params"""
    out = []
    for p in params:
        if is_const(p) and p.decl().kind() == Z3_OP_UNINTERPRETED: out.append(p)
        else: out.append(p.arg(0))
    return out


def pair_diff(RA, RB):
    terms = []
    for (pa, ka, sa) in RA['paths']:
        for (pb, kb, sb) in RB['paths']:
            c = And(*(pa + pb)) if (pa or pb) else BoolVal(True)
            if ka != kb: terms.append(c); continue
            e = snap_eq(sa, sb)
            ne = simplify(Not(e))
            if is_false(ne): continue
            terms.append(And(c, ne))
    return Or(*terms) if terms else BoolVal(False)


def cut_conds(R):
    return [(And(*pc) if pc else BoolVal(True), why) for pc, why in R['cuts']]


def decode(v):
    v = simplify(v)
    n = v.decl().name()
    if n == 'undef': return ['u']
    if n == 'null': return ['nl']
    if n == 'bool': return ['b', bool(is_true(simplify(v.arg(0))))]
    if n == 'num':
        x = simplify(v.arg(0))
        import struct
        if is_fp_value(x) and x.isNaN(): return ['d', '7ff8000000000000']
        return ['d', '%016x' % simplify(fpToIEEEBV(x)).as_long()]
    if n == 'str':
        s = simplify(v.arg(0))
        units = []

        def rec(x):
            if x.decl().kind() == Z3_OP_SEQ_EMPTY: return
            if x.decl().kind() == Z3_OP_SEQ_UNIT: units.append(simplify(x.arg(0)).as_long()); return
            if x.decl().kind() == Z3_OP_SEQ_CONCAT:
                for c in x.children(): rec(c)
                return
            raise ValueError('seq')
        rec(s)
        return ['s', units]
    return ['o', simplify(v.arg(0)).as_long()]


def ufs_in(e, acc=None):
    acc = set() if acc is None else acc
    seen = set()

    def rec(x):
        if x.get_id() in seen: return
        seen.add(x.get_id())
        if is_app(x):
            if x.decl().kind() == Z3_OP_UNINTERPRETED and x.num_args() > 0: acc.add(x.decl().name())
            for c in x.children(): rec(c)
    rec(e)
    return acc


def check_equiv(RA, RB, params, timeout_ms=40000, nwit=5):
    """-> dict(status='equal'|'diff'|'unknown', cuts=[reasons], witnesses=[args], ufs=[..])"""
    t0 = time.time()
    diff = pair_diff(RA, RB)
    ca, cb = cut_conds(RA), cut_conds(RB)
    allcuts = ca + cb
    notcut = [Not(c) for c, _ in allcuts]
    consts = base_consts(params)
    res = {'cuts': sorted(set(w for _, w in allcuts)), 'ufs': sorted(ufs_in(diff))}
    # which cuts actually restrict the input space?
    active = set()
    for c, w in allcuts:
        s = Solver(); s.set('timeout', 8000); s.add(c)
        if s.check() != unsat: active.add(w)
    res['active_cuts'] = sorted(active)
    if is_false(simplify(diff)):
        res['status'] = 'equal'; res['domain'] = 'all'; res['secs'] = time.time() - t0; return res
    def solve(extra, label):
        s = Solver(); s.set('timeout', timeout_ms)
        s.add(*notcut); s.add(diff); s.add(*extra)
        r = s.check()
        return r, s
    r, s = solve([], 'all')
    if r == unsat:
        res['status'] = 'equal'; res['domain'] = 'all'
    elif r == unknown:
        res['status'] = 'unknown'; res['why'] = 'solver: ' + str(s.reason_unknown())
        # try prim-only as a second attempt
    else:
        wits = []
        extra = [Not(JV.is_obj(c)) for c in consts if c.sort() == JV]
        r2, s2 = solve(extra, 'prim')
        if r2 == unsat:
            res['status'] = 'equal'; res['domain'] = 'prim'
            res['note'] = 'a difference exists only when an argument is an outside object (not modelled)'
        elif r2 == unknown:
            res['status'] = 'unknown'; res['why'] = 'solver (prim-only): ' + str(s2.reason_unknown())
        else:
            res['status'] = 'diff'
            for k in range(nwit):
                m = s2.model()
                try:
                    wits.append([decode(m.eval(c, model_completion=True) if c.sort() == JV else _wrap(c, m)) for c in consts])
                except Exception as ex:
                    wits.append(None)
                blk = Or(*[c != m.eval(c, model_completion=True) for c in consts])
                s2.add(blk)
                if s2.check() != sat: break
            res['witnesses'] = [w for w in wits if w is not None]
    res['secs'] = time.time() - t0
    return res


def _wrap(c, m):
    v = m.eval(c, model_completion=True)
    if c.sort() == F64: return JV.num(v)
    if c.sort() == SEQ: return JV.str(v)
    return JV.bool(v)
