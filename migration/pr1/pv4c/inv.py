"""PV2: UNBOUNDED loops by a relational loop invariant (lockstep) found by Houdini.
Pattern used: both sides (JS original A, printed Rust B) have the same loops in the same order.  At each loop head the
variables the loop changes are replaced by fresh symbols (HAVOC), A-side symbols hA_*, B-side symbols hB_*.  One iteration of
cond+body is run symbolically from that general state.  A candidate invariant is kept only when it holds at loop entry and is
kept by one iteration (induction).  Candidates:
   EQ(v)    cross-side:  the A variable and the B variable with the same name (underscores/case ignored) have the same value
   unary    per side:    fin / int / nonneg-int / >=-1 / <= length of a string in scope / v <= w / type facts for generic values
Obligations (all checked by z3, a timeout counts as failed): (a) entry, (b) step, (c) lockstep: A and B take the same branch
(exit / next iteration / abrupt exit) at the same head.  The code after the loop is then run from the exit states of the one-iteration
run (so it is valid for any number of iterations), the final equality goal gets the EQ facts as assumptions.
If any obligation about (c) fails or a structure is not supported the result is UNSUPPORTED (the caller falls back to bounded unrolling)."""
import time, os
from sem import *
import engine
from engine import Engine, Out, Br, St, Unsupported, H, heap_id


_EN = Engine([])


def nn(n): return n.replace('_', '').lower()


class Inv:
    def __init__(self): self.reset_all()

    def reset_all(self):
        self.on = False; self.side = 'A'; self.dropped = set(); self.ids = {'A': {}, 'B': {}}; self.recs = {'A': {}, 'B': {}}; self.sorts = {}; self.trial_drops = set()
        self.notes = []; self.base = []

    def start_run(self, side, body):
        self.side = side; self.ids[side] = {}
        k = [0]

        def walk(x):
            if not isinstance(x, list) or not x: return
            if x[0] in ('while', 'for', 'dowhile') and isinstance(x[0], str):
                self.ids[side][id(x)] = k[0]; k[0] += 1
            for y in x: walk(y)
        walk(body)
        self.recs[side] = {}
        self.nloops = getattr(self, 'nloops', {}); self.nloops[side] = k[0]


INV = Inv()


def modified_names(*parts):
    out = set()

    def walk(x):
        if not isinstance(x, list) or not x: return
        if x[0] == 'assign' and isinstance(x[2], list) and x[2][0] == 'var': out.add(x[2][1])
        elif x[0] == 'update' and isinstance(x[3], list) and x[3][0] == 'var': out.add(x[3][1])
        for y in x: walk(y)
    for p in parts: walk(p)
    return out


def find_scope(st, name):
    for sc in reversed(st.scopes[1:]):
        if name in sc: return sc
    if name in st.scopes[0]: return st.scopes[0]
    return None


def hconst(side, k, name, tg):
    key = (side, k, nn(name))
    nm_ = 'h%s_%d_%s' % (side, k, nn(name))
    if tg == 'num': return JV.num(Const(nm_, F64))
    if tg == 'str': return JV.str(Const(nm_, SEQ))
    if tg == 'bool': return JV.bool(Const(nm_, BoolSort()))
    return Const(nm_, JV)


INV_EQN = Function('inv_eqn', F64, F64, BoolSort())
_RW = {}


def rw_eq(e):
    """inv_eqn(x, y) -> True when x and y are the same term, else Object.is(x, y)"""
    k = e.get_id()
    if k in _RW and _RW[k][0].eq(e): return _RW[k][1]
    if is_app(e) and e.decl().name() == 'inv_eqn':
        x, y = e.arg(0), e.arg(1)
        r = BoolVal(True) if simplify(x).eq(simplify(y)) else nsame(x, y)
    elif is_app(e) and e.num_args() > 0:
        r = e.decl()(*[rw_eq(c) for c in e.children()])
    else: r = e
    _RW[k] = (e, r)
    return r


def eqf(a, b):
    ta, tb = tag(a), tag(b)
    if ta == 'num' and tb == 'num': return INV_EQN(JV.n(a), JV.n(b))      # expanded to nsame in chk (after substitution), True when both sides are the same term
    if ta == 'str' and tb == 'str': return JV.s(a) == JV.s(b)
    if ta == 'bool' and tb == 'bool': return JV.b(a) == JV.b(b)
    if ta is None and tb is None: return a == b
    if ta is None and tb in ('num', 'str', 'bool'): return And({'num': JV.is_num, 'str': JV.is_str, 'bool': JV.is_bool}[tb](a), eqf(JV.num(JV.n(a)) if tb == 'num' else (JV.str(JV.s(a)) if tb == 'str' else JV.bool(JV.b(a))), b))
    if tb is None and ta in ('num', 'str', 'bool'): return eqf(b, a)
    return BoolVal(False)


def uform(kind, v, aux=None):
    """unary candidate formula on JV value v (aux: a string JV / another num JV)"""
    if kind.startswith('t'):
        m = {'tU_S': Or(JV.is_undef(v), JV.is_str(v)), 'tS': JV.is_str(v), 'tN': JV.is_num(v), 'tU_N': Or(JV.is_undef(v), JV.is_num(v)), 'tB': JV.is_bool(v), 'tU': JV.is_undef(v)}
        return m[kind]
    x = JV.n(v)
    fin = And(Not(fpIsNaN(x)), Not(fpIsInf(x)))
    if kind == 'fin': return fin
    if kind == 'int': return is_int(x)
    if kind == 'nn': return And(is_int(x), fpGEQ(x, ZERO))
    if kind == 'gem1': return And(is_int(x), fpGEQ(x, dbl(-1.0)))
    if kind == 'le_len': return And(is_int(x), fpGEQ(x, ZERO), fpLEQ(x, int_to_f(Length(JV.s(aux)))))
    if kind == 'gem1_le_len': return And(is_int(x), fpGEQ(x, dbl(-1.0)), fpLEQ(x, int_to_f(Length(JV.s(aux)))))
    if kind == 'ple': return And(Not(fpIsNaN(x)), Not(fpIsNaN(JV.n(aux))), fpLEQ(x, JV.n(aux)))
    raise Unsupported('cand ' + kind)


def specs_for(vals, strs):
    """vals: {nname: (jv, tag)}; strs: {sname: jv}.  -> list of spec (kind, nname, auxname, auxkind)"""
    out = []
    for n, (v, tg) in vals.items():
        if tg == 'num':
            for kd in ('fin', 'int', 'nn', 'gem1'): out.append((kd, n, None))
            if sum(1 for v_ in vals.values() if v_[1] == 'num') <= 4:
                for m, (w, tw) in vals.items():
                    if m != n and tw == 'num': out.append(('ple', n, ('n', m)))
        elif tg is None:
            for kd in ('tU_S', 'tS', 'tN', 'tU_N'): out.append((kd, n, None))
            for s_ in strs:
                for m, (w, tw) in vals.items():
                    if tw == 'num': out.append(('elem', n, ('si', s_, m)))     # cached element: v == s[i]
    return out


def ev_spec(sp, vals, strs):
    kd, n, aux = sp
    if kd == 'elem': return vals[n][0] == _EN._str_idx_val(JV.s(strs[aux[1]]), JV.n(vals[aux[2]][0]))
    a = None
    if aux is not None: a = strs[aux[1]] if aux[0] == 's' else vals[aux[1]][0]
    return uform(kd, vals[n][0], a)


def raw(v):
    return v.arg(0) if is_app(v) and v.num_args() == 1 and v.decl().name() in ('num', 'str', 'bool') else v


def eq_subst():
    """[(hB_raw, hA_raw)] for the active EQ keys: the two symbols are the same value, so B's symbol is replaced by A's"""
    out = []
    for k, n in eq_keys():
        if ('EQ', k, n) in INV.dropped or ('EQ', k, n) in INV.trial_drops: continue
        (hb, tb), (ha, ta) = INV.recs['B'][k][0]['havoc'][n], INV.recs['A'][k][0]['havoc'][n]
        if ta is None and tb in ('num', 'str', 'bool'): out.append((raw(hb), {'num': JV.n, 'str': JV.s, 'bool': JV.b}[tb](ha)))
        elif tb is None and ta in ('num', 'str', 'bool'): out.append((hb, ha))
        else: out.append((raw(hb), raw(ha)))
    return out


def eq_mixed_facts():
    """when A's value is generic and B's is typed, A's symbol must be of that type (part of EQ)"""
    out = []
    for k, n in eq_keys():
        if ('EQ', k, n) in INV.dropped or ('EQ', k, n) in INV.trial_drops: continue
        (hb, tb), (ha, ta) = INV.recs['B'][k][0]['havoc'][n], INV.recs['A'][k][0]['havoc'][n]
        if ta is None and tb in ('num', 'str', 'bool'): out.append({'num': JV.is_num, 'str': JV.is_str, 'bool': JV.is_bool}[tb](ha))
    return out


def chk(assump, goal, ms=int(os.environ.get("INV_CHK_MS", "8000"))):
    assump = list(assump) + list(INV.base)      # facts about the parameters (Option<f64> = undefined or number, string length bounds)
    sub = eq_subst()
    if sub:
        assump = [substitute(a, *sub) for a in assump] + eq_mixed_facts(); goal = substitute(goal, *sub)
    goal = simplify(rw_eq(goal)); assump = [rw_eq(a) for a in assump]
    if is_false(goal): return 'unsat'
    # cheap syntactic contradiction: a literal and its negation among the top-level conjuncts (the two sides built the same condition)
    lits = {}; stack = [simplify(a) for a in assump] + [goal]
    while stack:
        x = stack.pop()
        if is_true(x): continue
        if is_false(x): return 'unsat'
        if is_and(x): stack.extend(x.children()); continue
        lits[x.get_id()] = x
    for lid, l in lits.items():
        nl = simplify(Not(l))
        if nl.get_id() in lits and lits[nl.get_id()].eq(nl): return 'unsat'
    s = Solver(); s.set('timeout', ms)
    s.add(*assump); s.add(goal)
    r = s.check()
    if r == unsat:
        import dual; dual.dump('inv', list(assump) + [goal])
    return 'unsat' if r == unsat else ('sat' if r == sat else 'unknown')


def loop_inv(self, s, st, labels):
    """replacement for Engine.loop when INV.on"""
    k = s[0]
    if k == 'dowhile': raise Unsupported('inv: do-while')
    lid = INV.ids[INV.side].get(id(s))
    if lid is None: raise Unsupported('inv: loop not in the entry function')
    st.scopes.append({})
    outs = []; active = [st]
    if k == 'for':
        init = s[1]
        if init is not None:
            n, o = self.ex(init, st); outs += o; active = n
        cond, update, body = s[2], s[3], s[4]
    else: cond, update, body = s[1], None, s[2]
    mods = modified_names(cond, update, body)
    norm_exit = []
    recs = INV.recs[INV.side].setdefault(lid, [])
    for a in active:
        side = INV.side
        for tn in engine.TABLES: self.lookup(tn, a)        # module tables are allocated before the heap is compared
        # which modified names are visible variables now
        names = {}
        for m in sorted(mods):
            sc = find_scope(a, m)
            if sc is None: continue
            names.setdefault(nn(m), []).append(m)
        names = {k2: v[0] for k2, v in names.items() if len(v) == 1}
        h = a.fork()
        vals_e = {}; havoc = {}
        for k2, m in names.items():
            v0 = self.lookup(m, a); tg = tag(v0)
            if tg == 'undef': tg = None
            vals_e[k2] = (v0, tg)
            hv = hconst(side, lid, m, tg); havoc[k2] = (hv, tg)
            find_scope(h, m)[m] = hv
        strs = {}
        for sc in a.scopes:
            for nm_, v in sc.items():
                if tag(v) == 'str' and nn(nm_) not in names: strs[nm_] = v
        sp = [x for x in specs_for({k2: (hv, tg) for k2, (hv, tg) in havoc.items()}, strs) if (side, lid) + x[:2] + (str(x[2]),) not in INV.dropped]
        # entry values must have the same kinds as the havoc'd ones (else the spec is meaningless at entry): kinds come from entry tags
        hvals = {k2: (hv, tg) for k2, (hv, tg) in havoc.items()}
        for x in sp: h.pc.append(ev_spec(x, hvals, strs))
        rec = {'pc': list(a.pc), 'ventry': vals_e, 'strs': strs, 'specs': sp, 'havoc': hvals, 'names': names, 'exits': [], 'steps': [], 'outs': [], 'heap': {kk: (hh.kind, len(hh.items), len(hh.props)) for kk, hh in a.heap.items()}}
        recs.append(rec)
        if len(recs) > 6: raise Unsupported('inv: too many entries to one loop')
        # one iteration from the general state
        body_states = []; exits = []
        if cond is None: body_states.append(h)
        else:
            norm, o = self.lift(self.ev(cond, h)); outs += o
            for x in o: rec['outs'].append(x.st.pc)
            for c, s2 in norm:
                for t, s3 in self.split(truthy(c), s2):
                    (body_states if t else exits).append(s3)
        steps = []
        for b in body_states:
            n, o = self.ex(body, b); cont = list(n)
            for x in o:
                if x.k == 'break' and (x.v is None or x.v in labels): exits.append(x.st)
                elif x.k == 'continue' and (x.v is None or x.v in labels): cont.append(x.st)
                else: outs.append(x); rec['outs'].append(x.st.pc)
            for c in cont:
                if update is not None:
                    nn_, o2 = self.lift(self.ev(update, c)); outs += o2
                    for x in o2: rec['outs'].append(x.st.pc)
                    steps += [x[1] for x in nn_]
                else: steps.append(c)
        for c in steps:
            for kk, hh in c.heap.items():
                if kk in rec['heap'] and rec['heap'][kk] != (hh.kind, len(hh.items), len(hh.props)): raise Unsupported('inv: loop changes the heap')
            for k2, m in names.items():
                if 'obj(' in str(self.lookup(m, c)): raise Unsupported('inv: loop variable holds an object')
            rec['steps'].append((list(c.pc), {k2: (self.lookup(m, c), tg) for k2, m in names.items() for (hv, tg) in [havoc[k2]]}))
        for e in exits: rec['exits'].append(list(e.pc))
        norm_exit += exits
    for x in norm_exit: x.scopes.pop()
    for x in outs:
        if x.k in ('ret', 'throw', 'break', 'continue'): x.st.scopes.pop()
    return (self.merge(norm_exit) if len(norm_exit) > 1 else norm_exit), outs


_orig_loop = Engine.loop


def loop_dispatch(self, s, st, labels):
    if INV.on: return loop_inv(self, s, st, labels)
    return _orig_loop(self, s, st, labels)


Engine.loop = loop_dispatch


def eq_keys():
    """all (loopidx, nname) EQ candidates available (both sides have the var with the same kind)"""
    out = []
    for k, ra in INV.recs['A'].items():
        rb = INV.recs['B'].get(k, [])
        if not rb: continue
        common = None
        for r in ra + rb:
            s_ = {n for n, (hv, tg) in r['havoc'].items()}
            common = s_ if common is None else common & s_
        for n in sorted(common or ()):
            kinds = {r['havoc'][n][1] for r in ra + rb}
            if len(kinds) == 1 or (len(kinds) == 2 and None in kinds and kinds - {None} <= {'num', 'str', 'bool'}): out.append((k, n))
    return out


def eq_assume():
    """EQ facts (active) as z3 formulas over the havoc symbols"""
    out = []
    for k, n in eq_keys():
        if ('EQ', k, n) in INV.dropped: continue
        ra = INV.recs['A'][k][0]; rb = INV.recs['B'][k][0]
        out.append(eqf(ra['havoc'][n][0], rb['havoc'][n][0]))
    return out


def check_obligations(deadline):
    """-> (newly dropped keys set). raises Unsupported when lockstep (c) fails"""
    if INV.nloops['A'] != INV.nloops['B']: raise Unsupported('inv: loop counts differ')
    G = eq_assume(); drops = set()
    # unary, per side
    for side in 'AB':
        for k, recs in INV.recs[side].items():
            for r in recs:
                if time.time() > deadline: raise Unsupported('inv: time')
                # specs at the havoc state: evaluate on entry/step values
                for sp in r['specs']:
                    key = (side, k) + sp[:2] + (str(sp[2]),)
                    if key in drops: continue
                    ok = True
                    if chk(r['pc'] + G, Not(ev_spec(sp, {n: v for n, v in r['ventry'].items()}, r['strs']))) != 'unsat': ok = False
                    if ok:
                        for pc, vals in r['steps']:
                            if chk(pc + G, Not(ev_spec(sp, vals, r['strs']))) != 'unsat':
                                ok = False
                                if os.environ.get('INVDBG2') and sp[0] == 'gem1':
                                    sv_ = Solver(); sv_.add(*pc); sv_.add(*G); sv_.add(Not(ev_spec(sp, vals, r['strs']))); print('FAIL', key, sv_.check()); print([str(p)[:300] for p in pc]); print({n: str(v[0])[:300] for n, v in vals.items()})
                                break
                    if not ok: drops.add(key)
    # entry kinds must match for specs (tag mismatch of a candidate would make JV.n meaningless): handled by havoc tag = entry tag
    # cross-side EQ and lockstep
    for k, n in eq_keys():
        if ('EQ', k, n) in INV.dropped: continue
    for k in sorted(INV.recs['A']):
        ra, rb = INV.recs['A'][k], INV.recs['B'].get(k, [])
        if not rb: raise Unsupported('inv: loop only on one side')
        for A in ra:
            for B in rb:
                if time.time() > deadline: raise Unsupported('inv: time')
                if chk(A['pc'] + B['pc'] + G, BoolVal(True)) == 'unsat': continue
                for n in eq_keys():
                    if n[0] != k or ('EQ', k, n[1]) in INV.dropped or ('EQ', k, n[1]) in drops: continue
                    nm_ = n[1]
                    if nm_ not in A['ventry'] or nm_ not in B['ventry']: drops.add(('EQ', k, nm_)); continue
                    ok = chk(A['pc'] + B['pc'] + G, Not(eqf(A['ventry'][nm_][0], B['ventry'][nm_][0]))) == 'unsat'
                    if ok:
                        for pa, va in A['steps']:
                            for pb, vb in B['steps']:
                                if nm_ not in va or nm_ not in vb: ok = False; break
                                rr_ = chk(pa + pb + G, Not(eqf(va[nm_][0], vb[nm_][0])))
                                if rr_ != 'unsat':
                                    ok = False
                                    if os.environ.get('INVDBG2'): print('EQ STEP FAIL', nm_, rr_, 'A', str(simplify(va[nm_][0]))[:600], 'B', str(simplify(vb[nm_][0]))[:600], 'PA', [str(p)[:200] for p in pa[len(A['pc']):]], 'PB', [str(p)[:200] for p in pb[len(B['pc']):]])
                                    break
                            if not ok: break
                    if not ok: drops.add(('EQ', k, nm_))
                # lockstep: category of each path
                catsA = [('exit', p) for p in A['exits']] + [('step', p) for p, _ in A['steps']] + [('out', p) for p in A['outs']]
                catsB = [('exit', p) for p in B['exits']] + [('step', p) for p, _ in B['steps']] + [('out', p) for p in B['outs']]
                for ca, pa in catsA:
                    for cb, pb in catsB:
                        if ca != cb and chk(pa + pb + G, BoolVal(True)) != 'unsat':
                            if os.environ.get('INVDBG2'):
                                print('A', ca, [str(p)[:400] for p in pa[len(A['pc']):]]); print('B', cb, [str(p)[:400] for p in pb[len(B['pc']):]]); print('G', [str(g)[:200] for g in G])
                            raise Unsupported('inv: not in lockstep (%s vs %s) at loop %d' % (ca, cb, k))
    return drops


def subst_snap(sn, sub):
    if sn[0] == 'prim': return ('prim', substitute(sn[1], *sub))
    if sn[0] == 'arr': return ('arr', [subst_snap(x, sub) for x in sn[1]])
    if sn[0] == 'obj': return ('obj', [(k, subst_snap(x, sub)) for k, x in sn[1]])
    if sn[0] == 'err': return ('err', sn[1], None if sn[2] is None else subst_snap(sn[2], sub))
    return sn


def subst_result(R, sub):
    """replace B's havoc symbols by A's (the EQ facts) in the paths of a run result"""
    if not sub: return R
    return dict(R, paths=[([substitute(p, *sub) for p in pc], k, subst_snap(sn, sub)) for pc, k, sn in R['paths']],
                cuts=[([substitute(p, *sub) for p in pc], why) for pc, why in R['cuts']])


def prove_loops(run_a, run_b, bodyA, bodyB, deadline, rounds=6, base=()):
    """run_a(), run_b(): execute the A / B function under INV.on, return result dicts.  -> (RA, RB, assume, summary)"""
    INV.reset_all(); INV.on = True; INV.base = list(base)
    try:
        for it in range(rounds):
            INV.start_run('A', bodyA); RA = run_a()
            INV.start_run('B', bodyB); RB = run_b()
            drops = check_obligations(deadline)
            if os.environ.get('INVDBG'): print('INV round', it, 'drops EQ', [d for d in drops if d[0] == 'EQ'], 'unary dropped', len([d for d in drops if d[0] != 'EQ']), flush=True)
            if not drops: break
            INV.dropped |= drops
        else: raise Unsupported('inv: no fixpoint')
        assume = eq_mixed_facts()
        sub = eq_subst()
        RB = subst_result(RB, sub)
        RA = subst_result(RA, [])
        summ = []
        for k in sorted(INV.recs['A']):
            eqs = [n for kk, n in eq_keys() if kk == k and ('EQ', k, n) not in INV.dropped]
            un = sorted({'%s(%s%s)' % (sp[0], sp[1], '' if sp[2] is None else ',' + sp[2][1]) for side in 'AB' for r in INV.recs[side].get(k, []) for sp in r['specs'] if (side, k) + sp[:2] + (str(sp[2]),) not in INV.dropped})
            summ.append({'loop': k, 'equal_vars': eqs, 'facts': un})
        return RA, RB, assume, summ
    finally:
        INV.on = False
