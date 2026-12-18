"""P2 equivalence check: one small goal per (path of A, path of B) pair, cheap pre-filter, two time levels, witness (incl. outside objects)."""
import time
from sem import *
from engine import snap_eq as _snap_eq
import dual


def snap_eq(a, b):
    """like engine.snap_eq, but two errors with the same class are equal when one side has no message text (class compared, message only when both known)"""
    if a[0] == 'err' and b[0] == 'err':
        if a[1] != b[1]: return BoolVal(False)
        if a[2] is None or b[2] is None: return BoolVal(True)
    return _snap_eq(a, b)
from equiv import cut_conds, base_consts, ufs_in, decode, collect_ogets, _wrap


def goals(RA, RB):
    """-> list of (condition, label). A goal is satisfiable = A and B can differ on that path pair."""
    out = []; seen = set()
    for ia, (pa, ka, sa) in enumerate(RA['paths']):
        for ib, (pb, kb, sb) in enumerate(RB['paths']):
            c = And(*(pa + pb)) if (pa or pb) else BoolVal(True)
            if ka != kb: g = c
            else:
                ne = simplify(Not(snap_eq(sa, sb)))
                if is_false(ne): continue
                g = And(c, ne) if not is_true(c) else ne
            g = simplify(g)
            if is_false(g): continue
            k = g.get_id()
            if k in seen: continue
            seen.add(k); out.append((g, (ia, ib)))
    return out


def check_equiv2(RA, RB, params, ms1=4000, ms2=25000, total_s=150, nwit=4, assume=(), consts=None):
    t0 = time.time()
    ca, cb = cut_conds(RA), cut_conds(RB)
    allcuts = ca + cb
    notcut = [Not(c) for c, _ in allcuts] + list(assume)
    consts = consts if consts is not None else base_consts(params)
    res = {'cuts': sorted(set(w for _, w in allcuts))}
    active = set()
    for c, w in allcuts:
        s = Solver(); s.set('timeout', 3000); s.add(c)
        if s.check() != unsat: active.add(w)
        else: dual.dump('cut', [c])
    res['active_cuts'] = sorted(active)
    G = goals(RA, RB)
    res['goals'] = len(G)
    ufs = set()
    for g, _ in G: ufs_in(g, ufs)
    res['ufs'] = sorted(ufs)
    if not G:
        res.update(status='equal', domain='all', secs=time.time() - t0); return res
    sat_goals = []; unk = []
    nb = len(notcut)
    for lvl, ms in ((1, ms1), (2, ms2)):
        todo = G if lvl == 1 else unk
        unk = []
        for g, lab in todo:
            if time.time() - t0 > total_s: unk.append((g, lab)); continue
            s = Solver(); s.set('timeout', ms); s.add(*notcut); s.add(g)
            r = s.check()
            if r == unsat: dual.dump('goal', list(notcut) + [g])
            if r == sat: sat_goals.append((g, lab, s))
            elif r == unknown: unk.append((g, lab))
        if sat_goals: break
    res['unknown_goals'] = len(unk)
    for g_, lab_ in unk: dual.dump('unk', list(notcut) + [g_])
    if not sat_goals:
        if unk:
            res.update(status='unknown', why='solver: timeout on %d of %d goals' % (len(unk), len(G)))
        else:
            res.update(status='equal', domain='all')
        res['secs'] = time.time() - t0; return res
    # a difference exists. find witnesses; prefer primitive-only ones
    wits_prim = []; wits_obj = []
    apps = []
    for g, lab, s in sat_goals[:6]: apps += collect_ogets(g)
    objc = [Not(JV.is_obj(c)) for c in consts if c.sort() == JV]

    def harvest(sv, out, k_max):
        for k in range(k_max):
            m = sv.model()
            try:
                out.append([decode(m.eval(c, model_completion=True), m, apps) if c.sort() == JV else decode(_wrap(c, m)) for c in consts])
            except Exception:
                pass
            sv.add(Or(*[c != m.eval(c, model_completion=True) for c in consts]))
            if sv.check() != sat: break
    prim_unknown = False
    for g, lab, s in sat_goals[:6]:
        s2 = Solver(); s2.set('timeout', ms1 * 2); s2.add(*notcut); s2.add(g); s2.add(*objc)
        r2 = s2.check()
        if r2 == sat: harvest(s2, wits_prim, nwit)
        elif r2 == unknown: prim_unknown = True
        if len(wits_prim) >= nwit: break
    if wits_prim:
        res.update(status='diff', witnesses=wits_prim[:nwit * 2])
    else:
        harvest(sat_goals[0][2], wits_obj, nwit)
        res.update(status='diff', witnesses=wits_obj, obj_only=True, prim_equal=(not prim_unknown and not unk and len(sat_goals) <= 6))
    res['secs'] = time.time() - t0
    return res
