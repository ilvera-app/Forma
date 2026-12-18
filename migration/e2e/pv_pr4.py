"""PR4: arrays of ANY length (no length bound) for the pv4 prover, by z3 sequences + the existing lockstep loop invariant (pv4/inv.py).

What is new (each listed in pr4/TRUST_ADD.md):
 A1  symbolic array value: a heap object of kind 'sarr' holding ONE z3 sequence (Seq(F64) / Seq(Seq16) / Seq(Bool) for typed input
     Vec params, Seq(JV) for arrays a loop builds). length = Length(seq); a[i] = seq[i] when i is an integer in range, else undefined
     (JS) / None (Rust v_index); push = Concat(seq, Unit(v)). Every other operation on such an object raises Unsupported (its items/props
     are a poison object, so code that does not know the kind cannot silently read it as an empty object).
 A2  Vec parameters (when every Vec element type is num/str/bool): ONE plan with a symbolic sequence per Vec parameter instead of the
     lengths 0..3 (types3.VEC_MAX). The sequence is shared by both sides (same input). Assumed: length < 2^32 (a JS array limit).
 A3  rewrites (pure, by the language rules):
     JS   `return P.reduce(function (a, x, ..) {..}, INIT)` (P a Vec parameter never assigned) ->
          `{ var __acc = INIT; for (var __pr4i = 0; __pr4i < P.length; __pr4i++) __acc = F(__acc, P[__pr4i], __pr4i, P); return __acc; }`
          (Array.prototype.reduce with an initial value on an array without holes that the callback cannot change: P is read-only (A1))
     Rust `for X in (P).iter().cloned() { B }` (P a Vec parameter) ->
          `{ let __pr4i = 0.0; while __pr4i < P.len() { let X = P[__pr4i]; __pr4i += 1.0; B } }`  (P is borrowed: not changed by B)
 A4  loop invariant for arrays: a loop variable that holds an array, or an array that the loop changes with push, is replaced at the
     loop head by a FRESH sequence (havoc) per side; candidate fact EQ = the two sequences are equal; kept only when z3 proves it at
     entry and after one iteration (same induction as inv.py for numbers). Allowed only when that array object is referenced by exactly
     that one variable (no alias) at entry and after the step, and holds only primitive elements.
     Also stricter than inv.py for every OTHER heap object that existed at loop entry: the step must not change it AT ALL (inv.py only
     compared item counts; a write of a different value into an old object is now refused).
 A5  Rust `x.clone()` / `to_vec()` / `to_owned()` of an array = a NEW object with the same content (value semantics). pv4 returned the
     same object (an alias), which is wrong for Rust when the copy or the original is changed afterwards.
"""
import os, re
from z3 import *
from sem import *
import engine
from engine import Engine, H, St, Unsupported, heap_id

ACTIVE = [False]          # set per function by prep_js: the function has a Vec parameter -> symbolic plans
JVSEQ = SeqSort(JV)
SORTS = {'num': F64, 'str': SEQ, 'bool': BoolSort(), 'jv': JV}


class _Poison:
    def _no(self, *a, **k): raise Unsupported('pr4: symbolic array used by an unsupported operation')
    __len__ = __iter__ = __getitem__ = __setitem__ = __contains__ = keys = items = values = get = append = extend = pop = insert = __bool__ = _no


POISON = _Poison()
_OTHER = object()


class SA:
    __slots__ = ('ek', 'seq', 'ro')

    def __init__(self, ek, seq, ro): self.ek = ek; self.seq = seq; self.ro = ro

    def __eq__(self, o): return isinstance(o, SA) and self.ek == o.ek and self.ro == o.ro and self.seq.eq(o.seq)

    def __ne__(self, o): return not self.__eq__(o)

    __hash__ = None


def new_sarr(ek, seq, ro=False): return H('sarr', POISON, POISON, SA(ek, seq, ro))


def is_s(h): return h is not None and h.kind == 'sarr'


def wrap(ek, e):
    if ek == 'num': return JV.num(e)
    if ek == 'str': return JV.str(e)
    if ek == 'bool': return JV.bool(e)
    return e


def elem_read(sa, n):
    """a[n] (n: F64 term): the element when n is an integer in 0..len-1, else undefined"""
    ok, fin = in_range_i(n, Length(sa.seq))
    return If(And(is_int(n), ok), wrap(sa.ek, sa.seq[fin]), UNDEF)


PRIM = ('num', 'str', 'bool', 'undef', 'null')


def push_elem(sa, v):
    t = tag(v)
    if sa.ro: raise Unsupported('pr4: push on a read-only (input) array')
    if sa.ek == 'jv':
        if t not in PRIM: raise Unsupported('pr4: push of a non-primitive value into a symbolic array')
        return SA('jv', Concat(sa.seq, Unit(v)), False)
    if t != sa.ek: raise Unsupported('pr4: push of a value of another kind')
    return SA(sa.ek, Concat(sa.seq, Unit({'num': JV.n, 'str': JV.s, 'bool': JV.b}[t](v))), False)


def jvseq_of(h):
    """content of an array heap object as Seq(JV) (only primitive items)"""
    if h.kind == 'sarr':
        if h.cls.ek != 'jv': raise Unsupported('pr4: typed input array used as a loop array')
        return h.cls.seq
    if h.kind != 'arr': raise Unsupported('pr4: not an array')
    us = []
    for x in h.items:
        if tag(x) not in PRIM: raise Unsupported('pr4: array item not primitive')
        us.append(Unit(x))
    return Empty(JVSEQ) if not us else (us[0] if len(us) == 1 else Concat(*us))


def _len_f(sa): return int_to_f(Length(sa.seq))


# ------------------------------------------------------------------ engine patches
def install():
    if getattr(engine, '_pr4', False) or os.environ.get('PR4_OFF') == '1': return     # PR4_OFF=1: debug only (old behaviour, for comparisons)
    engine._pr4 = True
    import rust3, inv, types3, p2eq
    import pv_pr3
    _oc = H.clone
    H.clone = lambda self: H('sarr', POISON, POISON, self.cls) if self.kind == 'sarr' else _oc(self)

    o_gm = Engine.get_member

    def get_member(self, o, k, st, opt=False):
        if not opt and tag(o) == 'obj':
            hid = heap_id(o)
            if hid is not None and hid in st.heap and st.heap[hid].kind == 'sarr':
                sa = st.heap[hid].cls; pk = self.prop_key(k)
                if pk is not None and pk[0] == 's':
                    if pk[1] == 'length': return self.V(JV.num(_len_f(sa)), st)
                    raise Unsupported('pr4: array member ' + pk[1])
                if tag(k) != 'num': raise Unsupported('pr4: array with non-number key')
                return self.V(elem_read(sa, JV.n(k)), st)
        return o_gm(self, o, k, st, opt)
    Engine.get_member = get_member

    o_ai = Engine.arr_index

    def arr_index(self, h, k):
        if h.kind == 'sarr':
            if tag(k) != 'num': raise Unsupported('pr4: array with non-number key')
            return elem_read(h.cls, JV.n(k))
        return o_ai(self, h, k)
    Engine.arr_index = arr_index

    o_ms = Engine.member_set

    def member_set(self, o, k, v, st, op='='):
        hid = heap_id(o)
        if hid is not None and hid in st.heap and st.heap[hid].kind == 'sarr': raise Unsupported('pr4: write into a symbolic array')
        return o_ms(self, o, k, v, st, op)
    Engine.member_set = member_set

    o_hm = Engine.heap_method

    def heap_method(self, hid, name, vals, st):
        h = st.heap[hid]
        if h.kind == 'sarr':
            if name == 'push' and len(vals) == 1:
                h.cls = push_elem(h.cls, vals[0]); return self.V(JV.num(_len_f(h.cls)), st)
            raise Unsupported('pr4: method %s on a symbolic array' % name)
        return o_hm(self, hid, name, vals, st)
    Engine.heap_method = heap_method

    o_sc = Engine.static_call

    def static_call(self, ns, name, vals, st):
        if ns == 'Array' and name == 'isArray' and vals:
            hid = heap_id(vals[0])
            if hid is not None and hid in st.heap and st.heap[hid].kind == 'sarr': return self.V(bv(True), st)
        for v in vals:
            hid = heap_id(v)
            if hid is not None and hid in st.heap and st.heap[hid].kind == 'sarr' and not (ns == 'Array' and name == 'isArray'):
                raise Unsupported('pr4: %s.%s on a symbolic array' % (ns, name))
        return o_sc(self, ns, name, vals, st)
    Engine.static_call = static_call

    def e_pr4call(self, e, st):     # A3: call of the reduce callback (same call as Engine's own reduce)
        return self.eval_list(e[2], st, lambda vals, s: self.call_fn(e[1], vals, s, None))
    Engine.e_pr4call = e_pr4call

    def e_pr4elem(self, e, st):     # A3: P[k] inside the rewritten reduce loop, k < P.length (loop condition), k = 0, 1, 2, ..: the element itself
        def f(vals, s):
            hid = heap_id(vals[0])
            if hid is None or hid not in s.heap or s.heap[hid].kind != 'sarr' or tag(vals[1]) != 'num': raise Unsupported('pr4: element of a non-array')
            sa = s.heap[hid].cls; ok, fin = in_range_i(JV.n(vals[1]), Length(sa.seq))
            return self.V(wrap(sa.ek, sa.seq[fin]), s)
        return self.eval_list([e[1], e[2]], st, f)
    Engine.e_pr4elem = e_pr4elem

    # merging two states: a symbolic array must be the same in both
    def mergeable(self, a, b):
        sa_ = {k for k, h in a.heap.items() if h.kind == 'sarr'} | {k for k, h in b.heap.items() if h.kind == 'sarr'}
        if not sa_: return o_mg(self, a, b)
        if a.heap.keys() != b.heap.keys(): return False
        for k in sa_:
            if a.heap[k].kind != 'sarr' or b.heap[k].kind != 'sarr' or a.heap[k].cls != b.heap[k].cls: return False
        a2 = St(a.pc, a.scopes, {k: h for k, h in a.heap.items() if k not in sa_}, a.nid)
        b2 = St(b.pc, b.scopes, {k: h for k, h in b.heap.items() if k not in sa_}, b.nid)
        return o_mg(self, a2, b2)
    o_mg = Engine.mergeable
    Engine.mergeable = mergeable

    def merge2(self, a, b):
        sa_ = {k for k, h in a.heap.items() if h.kind == 'sarr'}
        if not sa_: return o_m2(self, a, b)
        a2 = St(a.pc, a.scopes, {k: h for k, h in a.heap.items() if k not in sa_}, a.nid)
        b2 = St(b.pc, b.scopes, {k: h for k, h in b.heap.items() if k not in sa_}, b.nid)
        n = o_m2(self, a2, b2)
        for k in sa_: n.heap[k] = a.heap[k].clone()      # equal in a and b (mergeable)
        return n
    o_m2 = Engine.merge2
    Engine.merge2 = merge2

    # results
    o_snap = engine.snapshot

    def snapshot(v, st, depth=0):
        hid = heap_id(v)
        if hid is not None and hid in st.heap and st.heap[hid].kind == 'sarr':
            sa = st.heap[hid].cls
            return ('sarr', sa.ek, sa.seq)
        return o_snap(v, st, depth)
    engine.snapshot = snapshot; rust3.snapshot = snapshot

    o_se = engine.snap_eq

    def snap_eq(a, b):
        if a[0] == 'sarr' or b[0] == 'sarr':
            def jv(x):
                if x[0] == 'sarr':
                    if x[1] != 'jv': return None
                    return x[2]
                if x[0] == 'arr':
                    us = []
                    for it in x[1]:
                        if it[0] != 'prim' or tag(it[1]) not in PRIM: raise Unsupported('pr4: compare symbolic array with nested array')
                        us.append(Unit(it[1]))
                    return Empty(JVSEQ) if not us else (us[0] if len(us) == 1 else Concat(*us))
                return _OTHER
            if a[0] == 'sarr' and b[0] == 'sarr' and a[1] == b[1]: return a[2] == b[2]
            x, y = jv(a), jv(b)
            if x is _OTHER or y is _OTHER: return BoolVal(False)
            if x is None or y is None: raise Unsupported('pr4: compare typed input array')
            return x == y
        return o_se(a, b)
    engine.snap_eq = snap_eq; p2eq._snap_eq = snap_eq

    # A5 Rust clone of an array = new object
    o_rm = rust3.Rust3Engine.rmeth

    def rmeth(self, r, name, vals, st):
        hid = heap_id(r)
        if hid is not None and hid in st.heap and st.heap[hid].kind in ('arr', 'sarr'):
            h = st.heap[hid]
            if name in ('clone', 'to_vec', 'to_owned') and not vals:
                return self.V(st.alloc(H('sarr', POISON, POISON, SA(h.cls.ek, h.cls.seq, False)) if h.kind == 'sarr' else H('arr', items=list(h.items))), st)
            if h.kind == 'sarr':
                sa = h.cls
                if name == 'len' and not vals: return self.V(JV.num(_len_f(sa)), st)
                if name == 'is_empty' and not vals: return self.V(JV.bool(Length(sa.seq) == 0), st)
                if name == 'push' and len(vals) == 1: h.cls = push_elem(sa, vals[0]); return self.V(UNDEF, st)
                if name in ('iter', 'cloned', 'as_slice') and not vals: return self.V(r, st)
                raise Unsupported('pr4: rust method %s on a symbolic array' % name)
        return o_rm(self, r, name, vals, st)
    rust3.Rust3Engine.rmeth = rmeth

    o_rc = rust3.Rust3Engine.e_rcall

    def e_rcall(self, e, st):
        if e[1] == 'pr4_elem':      # A3: the element of the rewritten for loop
            def k(vals, s):
                hid = heap_id(vals[0])
                if hid is None or hid not in s.heap or s.heap[hid].kind not in ('sarr',): raise Unsupported('pr4: element of a non-array')
                sa = s.heap[hid].cls; ok, fin = in_range_i(JV.n(vals[1]), Length(sa.seq))
                return self.V(wrap(sa.ek, sa.seq[fin]), s)      # the loop condition keeps the index in 0..len-1 (an integer: start 0, step 1)
            return self.eval_list(e[2], st, k)
        return o_rc(self, e, st)
    rust3.Rust3Engine.e_rcall = e_rcall

    # A2 plans
    o_plans = types3.plans

    def plans(types):
        if not ACTIVE[0]: return o_plans(types)
        out, has_vec = o_plans(types)
        if not has_vec: return out, has_vec
        seen = set(); res = []
        for p in out:
            key = tuple(sorted(p.cases.items()))
            if key in seen: continue
            seen.add(key); p.vlen = 'sym'; res.append(p)
        return res, False
    types3.plans = plans
    o_val = types3.Plan.val

    def val(self, t, name, st, rust):
        if self.vlen == 'sym' and not isinstance(t, str) and t[0] == 'vec':
            ek = t[1] if t[1] in ('num', 'str', 'bool') else None
            if ek is None: raise Unsupported('pr4: Vec element type')
            c = Const(name, SeqSort(SORTS[ek]))
            self.assume.append(Length(c) < 2 ** 32)
            return st.alloc(new_sarr(ek, c, True))
        return o_val(self, t, name, st, rust)
    types3.Plan.val = val

    # Rust rewrite A3 (only when ACTIVE)
    o_p3 = rust3.parse3

    def parse3(text):
        r = o_p3(text)
        if ACTIVE[0]:
            fns, consts, first = r
            fn = fns[first]
            vecp = [p['pat'][1] for p, t in zip(fn['params'], fn.get('ptypes') or []) if re.match(r'&\[|Vec<', str(t))]
            fn['body'] = rw_rust(fn['body'], set(vecp))
        return r
    rust3.parse3 = parse3

    # A4 loop invariant
    inv.loop_inv = loop_inv2
    o_ss = inv.subst_snap

    def subst_snap(sn, sub):
        if sn[0] == 'sarr': return ('sarr', sn[1], substitute(sn[2], *sub))
        return o_ss(sn, sub)
    inv.subst_snap = subst_snap
    o_eqf = inv.eqf

    def eqf(a, b):
        if isinstance(a, SeqRef) and isinstance(b, SeqRef) and a.sort() == JVSEQ and b.sort() == JVSEQ: return a == b
        if (isinstance(a, SeqRef) and a.sort() == JVSEQ) or (isinstance(b, SeqRef) and b.sort() == JVSEQ): return BoolVal(False)
        return o_eqf(a, b)
    inv.eqf = eqf
    if os.environ.get('PR4_NOSLICE') != '1': install_slice()


# ------------------------------------------------------------------ A3 rewrites
def _mentions_var(x, name):
    if isinstance(x, list):
        if len(x) == 2 and x[0] == 'var' and x[1] == name: return True
        return any(_mentions_var(y, name) for y in x)
    if isinstance(x, dict): return any(_mentions_var(y, name) for y in x.values())
    return False


def _assigned(x, name):
    if isinstance(x, list) and x:
        if x[0] == 'assign' and isinstance(x[2], list) and x[2][:2] == ['var', name]: return True
        if x[0] == 'update' and isinstance(x[3], list) and x[3][:2] == ['var', name]: return True
        if x[0] in ('var', 'let', 'const') and isinstance(x[1], list) and x[1][:2] == ['pvar', name]: return True
        return any(_assigned(y, name) for y in x)
    if isinstance(x, dict): return any(_assigned(y, name) for y in x.values())
    return False


def prep_js(f, types):
    """called by the glue at the start of prove_one. Sets ACTIVE; returns f with the reduce rewrite (a copy, the original is kept)"""
    import types3
    tt = []
    try: tt = [types3.parse_type(x) for x in types]
    except Exception: pass
    vec = [i for i, t in enumerate(tt) if not isinstance(t, str) and t[0] == 'vec']
    ACTIVE[0] = bool(vec) and os.environ.get('PR4_SYMVEC', '1') == '1'
    if not ACTIVE[0]: return f
    fn = f['fn']
    pnames = [p['pat'][1] for p in fn['params'] if p['pat'][0] == 'pvar']
    vnames = {pnames[i] for i in vec if i < len(pnames)}
    body = list(fn['body']); changed = False
    for j, s in enumerate(body):
        e = None
        if s[0] == 'return' and s[1] is not None: e = s[1]
        if e is None or e[0] != 'mcall' or e[2] != 'reduce' or len(e[3]) != 2 or e[3][0][0] != 'fn' or (len(e) > 4 and e[4]): continue
        P = e[1]
        if P[0] != 'var' or P[1] not in vnames or _assigned(fn['body'], P[1]): continue
        cb = e[3][0][1]
        if _mentions_var(cb, P[1]) or _mentions_var(cb, '__acc') or _mentions_var(cb, '__pr4i'): continue
        I = ['var', '__pr4i']
        loop = ['for', ['var', ['pvar', '__pr4i'], ['num', 0]], ['bin', 'lt', I, ['get', P, ['str', 'length'], False]], ['update', '++', False, I],
                ['block', [['expr', ['assign', '=', ['var', '__acc'], ['pr4call', cb, [['var', '__acc'], ['pr4elem', P, I], I, P]]]]]]]
        body[j] = ['block', [['var', ['pvar', '__acc'], e[3][1]], loop, ['return', ['var', '__acc']]]]
        changed = True
    if not changed: return f
    return dict(f, fn=dict(fn, body=body))


def rw_rust(body, vecp):
    def st(s):
        if isinstance(s, list) and s and s[0] == 'expr' and isinstance(s[1], list) and s[1][0] == 'rfor':
            _, X, it, blk = s[1]
            if (isinstance(it, list) and it[0] == 'rmeth' and it[2] == 'cloned' and not it[3] and it[1][0] == 'rmeth' and it[1][2] == 'iter' and not it[1][3]
                    and it[1][1][0] == 'var' and it[1][1][1] in vecp):
                P = it[1][1]
                I = ['var', '__pr4i']
                return ['block', [['let', ['pvar', '__pr4i'], ['rnum', 0.0]],
                                  ['while', ['rwhile_c', ['rbin', '<', I, ['rmeth', P, 'len', []]]],
                                   ['block', [['let', ['pvar', X], ['rcall', 'pr4_elem', [P, I]]], ['expr', ['assign', '+=', I, ['rnum', 1.0]]], blk]]]]]
        if isinstance(s, list) and s and s[0] == 'block': return ['block', [st(x) for x in s[1]]]
        return s
    return [st(x) for x in body]


# ------------------------------------------------------------------ A4 loop invariant with arrays
_HID = {'A': 7_000_000, 'B': 8_000_000}


def _obj_ids(t, out):
    """heap ids mentioned in a z3 JV term"""
    if not is_expr(t): return
    stack = [t]; seen = set()
    while stack:
        x = stack.pop()
        if x.get_id() in seen: continue
        seen.add(x.get_id())
        if is_app(x) and x.decl().name() == 'obj' and x.num_args() == 1 and is_int_value(x.arg(0)): out.add(x.arg(0).as_long())
        if is_app(x): stack.extend(x.children())


def _refs(st, hid, skip):
    """number of references to heap object hid in the state, not counting the scope slot `skip` (scope dict id, name)"""
    n = 0
    for sc in st.scopes:
        for nm, v in sc.items():
            if (id(sc), nm) == skip: continue
            ids = set(); _obj_ids(v, ids) if is_expr(v) else None
            if hid in ids: n += 1
    for k, h in st.heap.items():
        if h.kind == 'sarr': continue
        for v in list(h.items) + list(h.props.values()):
            ids = set(); _obj_ids(v, ids) if is_expr(v) else None
            if hid in ids: n += 1
    return n


class _Sig:
    """full content of a heap object; holds the z3 terms themselves (ids of dropped terms can be reused, so they are not compared)"""
    __slots__ = ('kind', 'items', 'props', 'cls')

    def __init__(self, h):
        self.kind = h.kind
        if h.kind == 'sarr':
            self.items = (h.cls.seq,); self.props = (); self.cls = (h.cls.ek, h.cls.ro)
        else:
            self.items = tuple(h.items); self.props = tuple(sorted(h.props.items(), key=lambda kv: kv[0])); self.cls = repr(h.cls)

    @staticmethod
    def _same(x, y):
        if is_expr(x) and is_expr(y): return x.eq(y) or simplify(x).eq(simplify(y))
        if is_expr(x) or is_expr(y): return False
        return repr(x) == repr(y)

    def __eq__(self, o):
        if self.kind != o.kind or self.cls != o.cls or len(self.items) != len(o.items) or len(self.props) != len(o.props): return False
        if any(not self._same(x, y) for x, y in zip(self.items, o.items)): return False
        return all(ka == kb and self._same(va, vb) for (ka, va), (kb, vb) in zip(self.props, o.props))

    def __ne__(self, o): return not self.__eq__(o)

    __hash__ = None


def _sig(h): return _Sig(h)


def _mutated_names(*parts):
    out = set()

    def walk(x):
        if not isinstance(x, list) or not x: return
        if x[0] in ('mcall', 'rmeth') and isinstance(x[1], list) and x[1][:1] == ['var'] and x[2] in engine.MUTATORS: out.add(x[1][1])
        for y in x: walk(y)
    for p in parts: walk(p)
    return out


def loop_inv2(self, s, st, labels):
    """inv.loop_inv + A4 (arrays). Same structure; the differences are marked PR4."""
    import inv
    from inv import INV, nn, find_scope, hconst, specs_for, ev_spec, modified_names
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
    mods = modified_names(cond, update, body) | _mutated_names(cond, update, body)      # PR4: also arrays changed by push
    norm_exit = []
    recs = INV.recs[INV.side].setdefault(lid, [])
    for a in active:
        side = INV.side
        for tn in engine.TABLES: self.lookup(tn, a)
        names = {}
        for m in sorted(mods):
            sc = find_scope(a, m)
            if sc is None: continue
            names.setdefault(nn(m), []).append(m)
        names = {k2: v[0] for k2, v in names.items() if len(v) == 1}
        h = a.fork()
        vals_e = {}; havoc = {}; arrv = {}
        for j, (k2, m) in enumerate(sorted(names.items())):
            v0 = self.lookup(m, a)
            hid0 = heap_id(v0)
            if hid0 is not None and hid0 in a.heap and a.heap[hid0].kind in ('arr', 'sarr'):      # PR4 A4: array variable
                sc_a = find_scope(a, m)
                if _refs(a, hid0, (id(sc_a), m)) != 0: raise Unsupported('pr4: loop array has another reference')
                seq0 = jvseq_of(a.heap[hid0])
                hv = Const('h%s_%d_%s_arr' % (side, lid, k2), JVSEQ)
                nid = _HID[side] + 1000 * lid + j
                h.heap[nid] = new_sarr('jv', hv, False)
                find_scope(h, m)[m] = JV.obj(IntVal(nid))
                vals_e[k2] = (seq0, 'arr'); havoc[k2] = (hv, 'arr'); arrv[k2] = m
                continue
            if m not in modified_names(cond, update, body): continue      # PR4: pushed-to name that is not an array here: not a loop variable
            tg = tag(v0)
            if tg == 'undef': tg = None
            vals_e[k2] = (v0, tg)
            hv = hconst(side, lid, m, tg); havoc[k2] = (hv, tg)
            find_scope(h, m)[m] = hv
        names = {k2: m for k2, m in names.items() if k2 in havoc}
        strs = {}
        for sc in a.scopes:
            for nm_, v in sc.items():
                if tag(v) == 'str' and nn(nm_) not in names: strs[nm_] = v
        sp = [x for x in specs_for({k2: (hv, tg) for k2, (hv, tg) in havoc.items()}, strs) if (side, lid) + x[:2] + (str(x[2]),) not in INV.dropped]
        hvals = {k2: (hv, tg) for k2, (hv, tg) in havoc.items()}
        for x in sp: h.pc.append(ev_spec(x, hvals, strs))
        old = {kk: _sig(hh) for kk, hh in a.heap.items()}       # PR4: full content, not only the item count
        rec = {'pc': list(a.pc), 'ventry': vals_e, 'strs': strs, 'specs': sp, 'havoc': hvals, 'names': names, 'exits': [], 'steps': [], 'outs': [], 'heap': old}
        recs.append(rec)
        if len(recs) > 6: raise Unsupported('inv: too many entries to one loop')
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
            for kk, sg in old.items():
                if kk in c.heap and _sig(c.heap[kk]) != sg:
                    if os.environ.get('PR4_DBG'):
                        ha_, hc_ = a.heap[kk], c.heap[kk]
                        if ha_.kind != 'sarr' and hc_.kind != 'sarr':
                            print('PR4 DIFF', len(ha_.items), len(hc_.items), [(i, str(x)[:100], str(y)[:100]) for i, (x, y) in enumerate(zip(ha_.items, hc_.items)) if not simplify(x).eq(simplify(y))][:3], ha_.cls, hc_.cls, flush=True)
                    if os.environ.get('PR4_DBG'): print('PR4 HEAPCHG', kk, a.heap[kk].kind, [str(x)[:80] for x in (a.heap[kk].items if a.heap[kk].kind != 'sarr' else [])][:6], '->', [str(x)[:80] for x in (c.heap[kk].items if c.heap[kk].kind != 'sarr' else [])][:6], {k_: (str(v)[:60], str(c.heap[kk].props.get(k_))[:60]) for k_, v in (a.heap[kk].props.items() if a.heap[kk].kind != 'sarr' else [])}, flush=True)
                    raise Unsupported('inv: loop changes the heap')
                if kk not in c.heap: raise Unsupported('inv: heap object lost')
            vals = {}
            for k2, m in names.items():
                v = self.lookup(m, c)
                if k2 in arrv:      # PR4: the array the variable holds after the step
                    hid = heap_id(v)
                    if hid is None or hid not in c.heap or c.heap[hid].kind not in ('arr', 'sarr'): raise Unsupported('pr4: loop array variable lost its array')
                    if hid in old: raise Unsupported('pr4: loop array variable points to an old object')
                    sc_c = find_scope(c, m)
                    if _refs(c, hid, (id(sc_c), m)) != 0: raise Unsupported('pr4: loop array has another reference after the step')
                    vals[k2] = (jvseq_of(c.heap[hid]), 'arr'); continue
                if 'obj(' in str(v): raise Unsupported('inv: loop variable holds an object')
                vals[k2] = (v, havoc[k2][1])
            # PR4: no other live reference to a havoc'd array object (it must stay private to its variable)
            rec['steps'].append((list(c.pc), vals))
        for e in exits: rec['exits'].append(list(e.pc))
        norm_exit += exits
    for x in norm_exit: x.scopes.pop()
    for x in outs:
        if x.k in ('ret', 'throw', 'break', 'continue'): x.st.scopes.pop()
    return (self.merge(norm_exit) if len(norm_exit) > 1 else norm_exit), outs


# ------------------------------------------------------------------ A6 sound speed-up for loop-invariant checks: fewer assumptions
SLICE = {'tries': 0, 'unsat': 0}


def _consts(e, out, seen):
    stack = [e]
    while stack:
        x = stack.pop()
        if x.get_id() in seen: continue
        seen.add(x.get_id())
        if is_const(x) and x.decl().kind() == Z3_OP_UNINTERPRETED: out.add(x.decl().name())
        elif is_app(x): stack.extend(x.children())


def _size(e, cap=400):
    n = 0; stack = [e]; seen = set()
    while stack and n < cap:
        x = stack.pop()
        if x.get_id() in seen: continue
        seen.add(x.get_id()); n += 1
        if is_app(x): stack.extend(x.children())
    return n


def slice_unsat(assump, goal, ms=3000):
    """unsat of (a subset of the assumptions) AND goal  =>  unsat of all assumptions AND goal (dropping assumptions only adds models)"""
    flat = []; stack = list(assump)
    while stack:
        x = stack.pop()
        if is_and(x): stack.extend(x.children())
        else: flat.append(x)
    gc = set(); _consts(goal, gc, set())
    sub_only = []; touch = []
    for x in flat:
        if _size(x) >= 400: continue
        cs = set(); _consts(x, cs, set())
        if cs <= gc: sub_only.append(x)
        if cs & gc or not cs: touch.append(x)
    for keep in (sub_only, touch):      # (1) facts only about the goal's own symbols, (2) facts that share a symbol with the goal
        if len(keep) == len(flat): continue
        s = Solver(); s.set('timeout', ms); s.add(*keep); s.add(goal)
        if s.check() == unsat: return True
    return False


def install_slice():
    import inv
    if getattr(inv, '_pr4slice', False): return
    oc = inv.chk

    def chk(assump, goal, ms=int(os.environ.get("INV_CHK_MS", "8000"))):
        if not ACTIVE[0]: return oc(assump, goal, ms)      # only for the array method (with it on, more facts were kept for diff_commonPrefix and its end goals timed out)
        SLICE['tries'] += 1
        try:
            a2 = list(assump) + list(inv.INV.base); g2 = goal
            sub = inv.eq_subst()
            if sub:
                a2 = [substitute(x, *sub) for x in a2] + inv.eq_mixed_facts(); g2 = substitute(g2, *sub)
            g2 = simplify(inv.rw_eq(g2)); a2 = [simplify(inv.rw_eq(x)) for x in a2]
            if slice_unsat(a2, g2):
                SLICE['unsat'] += 1; return 'unsat'
        except Exception:
            pass
        return oc(assump, goal, ms)
    inv.chk = chk
    inv._pr4slice = True
