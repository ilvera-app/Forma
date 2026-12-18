"""Symbolic executor for LW1 terms (and for the printed-Rust subset, see rust2.py).
State-set interpreter: forks on every undecided condition, merges states at joins when safe, unrolls loops to a bound
(states that need more iterations are recorded as CUTS: the proof then says 'bounded').
Result of running a function: paths (pc, kind, snapshot) + cuts (pc, reason)."""
import copy
from sem import *

import time as _time
DEADLINE = [None]
TABLES = {}      # name -> list of numbers: module-level typed-array tables, computed by running the real module in node (tables.mjs)


def py_parse_int(t):
    """parseInt(t) (radix undefined) for a concrete string t"""
    t = t.lstrip(' \t\n\v\f\r                 　﻿')
    sign = 1.0
    if t[:1] in ('+', '-'):
        if t[0] == '-': sign = -1.0
        t = t[1:]
    radix = 10
    if t[:2] in ('0x', '0X'): radix = 16; t = t[2:]
    digs = ''
    for ch in t:
        d = '0123456789abcdefghijklmnopqrstuvwxyz'.find(ch.lower())
        if d < 0 or d >= radix or not ch.isascii(): break
        digs += ch
    if not digs: return float('nan')
    return sign * float(int(digs, radix))
import re as _re
NOW_MS = Const('NOW_MS', F64)       # the clock: one unknown value, the same on both sides
def field_snake(n):
    r = _re.sub(r'[^\w]', '_', n); r = _re.sub(r'([a-z0-9])([A-Z])', lambda m: m.group(1) + '_' + m.group(2), r).lower()
    return ('_' + r) if r[:1].isdigit() else r
SUMM_JS = {}     # compositional proofs: callee name -> summary spec (the callee is PROVEN equal on both sides; callers use one uninterpreted function for it)
SUMM_RS = {}
SUMM_USED = []


def shape_of(sn):
    """snapshot -> shape (prim kinds only), None when not summarisable"""
    if sn[0] == 'prim':
        t = tag(sn[1])
        return ('prim', t) if t in ('num', 'str', 'bool') else None
    if sn[0] == 'arr':
        xs = [shape_of(x) for x in sn[1]]
        return None if any(x is None for x in xs) else ('arr', xs)
    if sn[0] == 'obj':
        xs = [(k, shape_of(x)) for k, x in sn[1]]
        return None if any(x is None for _, x in xs) else ('obj', xs)
    if sn[0] == 'date': return ('date',)
    return None


def summary_value(spec, vals, st, rust):
    """result of a summarised call: the callee's result shape with every leaf an uninterpreted function of the arguments"""
    kinds = spec['args']; base = spec['uf']
    raw = []
    for k, v in zip(kinds, vals):
        if tag(v) != k: return None
        raw.append(JV.n(v) if k == 'num' else JV.s(v) if k == 'str' else JV.b(v))
    asorts = [x.sort() for x in raw]
    cnt = [0]

    def build(sh):
        if sh[0] == 'prim':
            cnt[0] += 1; rs = {'num': F64, 'str': SEQ, 'bool': BoolSort()}[sh[1]]
            r = uf('%s_%d' % (base, cnt[0]), *asorts, rs)(*raw) if raw else uf('%s_%d' % (base, cnt[0]), rs)()
            return JV.num(r) if sh[1] == 'num' else JV.str(r) if sh[1] == 'str' else JV.bool(r)
        if sh[0] == 'arr': return st.alloc(H('arr', items=[build(x) for x in sh[1]]))
        if sh[0] == 'obj': return st.alloc(H('obj', props={(field_snake(k) if rust else k): build(x) for k, x in sh[1]}))
        if sh[0] == 'date':
            cnt[0] += 1
            r = uf('%s_%d' % (base, cnt[0]), *asorts, F64)(*raw)
            return st.alloc(H('date', props={'ms': JV.num(timeclip(r))}))
    return build(spec['shape'])


LOCAL0 = 1_000_000      # ids of heap objects made inside the function
OPAQ0 = 5_000_000       # ids of opaque outside values (require(..), module imports)
PROTO_NAMES = set('constructor toString valueOf hasOwnProperty isPrototypeOf propertyIsEnumerable toLocaleString __proto__ __defineGetter__ __defineSetter__ __lookupGetter__ __lookupSetter__ charAt charCodeAt codePointAt concat endsWith includes indexOf lastIndexOf localeCompare match matchAll normalize padEnd padStart repeat replace replaceAll search slice split startsWith substring substr toLowerCase toUpperCase trim trimStart trimEnd trimLeft trimRight at anchor big blink bold fixed fontcolor fontsize italics link small strike sub sup isWellFormed toWellFormed'.split())
MUTATORS = {'push', 'pop', 'shift', 'unshift', 'splice', 'sort', 'reverse', 'fill', 'copyWithin', 'set', 'delete', 'add', 'clear', 'write', 'ior', 'setn', 'ishrn', 'shln', 'maskn'}


class H:  # a heap object made inside the function
    __slots__ = ('kind', 'items', 'props', 'cls')

    def __init__(self, kind, items=None, props=None, cls=None):
        self.kind = kind; self.items = items if items is not None else []; self.props = props if props is not None else {}; self.cls = cls

    def clone(self): return H(self.kind, list(self.items), dict(self.props), self.cls)


class St:
    __slots__ = ('pc', 'scopes', 'heap', 'nid')

    def __init__(self, pc, scopes, heap, nid): self.pc = pc; self.scopes = scopes; self.heap = heap; self.nid = nid

    def fork(self, extra=None):
        return St(self.pc + ([extra] if extra is not None else []), [dict(s) for s in self.scopes], {k: h.clone() for k, h in self.heap.items()}, self.nid)

    def alloc(self, h):
        i = self.nid; self.nid += 1; self.heap[i] = h; return JV.obj(IntVal(i))


class Br:
    __slots__ = ('k', 'v', 'st')   # k: 'v' value, 'throw', 'sc' (optional-chain short circuit)

    def __init__(self, k, v, st): self.k = k; self.v = v; self.st = st


class Out:
    __slots__ = ('k', 'v', 'st')   # k: ret throw break continue

    def __init__(self, k, v, st): self.k = k; self.v = v; self.st = st


def heap_id(v):
    s = simplify(v)
    if is_app(s) and s.decl().name() == 'obj':
        a = simplify(s.arg(0))
        if is_int_value(a):
            i = a.as_long()
            return i
    return None


class Engine:
    summ = SUMM_JS

    def __init__(self, prog, bound=6, maxstates=64, depth=5, lang='js'):
        self.bound = bound; self.maxstates = maxstates; self.maxdepth = depth
        self.cuts = []; self.fndefs = {}; self.vardefs = {}; self.steps = 0; self.math_alias = {}
        self.notes = set(); self._depth = 0
        self._feas = {}
        for st in prog: self.index_top(st)

    # ---------------- module index
    def index_top(self, s):
        k = s[0]
        if k in ('const', 'let', 'var') and s[1][0] == 'pobj' and s[2] == ['var', 'Math'] and not s[1][2]:
            for key, p in s[1][1]:
                if key[0] == 'str' and p[0] == 'pvar': self.math_alias[p[1]] = key[1]
            return
        if k == 'fndecl': self.fndefs[s[1]] = s[2]
        elif k in ('const', 'let', 'var'):
            if s[1][0] == 'pvar' and s[2] is not None:
                if s[2][0] == 'fn': self.fndefs[s[1][1]] = s[2][1]
                else: self.vardefs[s[1][1]] = s[2]
        elif k == 'multi':
            for x in s[1]: self.index_top(x)
        elif k == 'expr' and s[1][0] == 'call' and s[1][1][0] == 'fn' and not s[1][1][1].get('exprBody') and not s[1][1][1]['params']:
            for x in s[1][1][1]['body']: self.index_top(x)       # module wrapped in an IIFE

    # ---------------- helpers
    _fvm = {}

    def fv(self, x):
        k = x.get_id()
        hit = Engine._fvm.get(k)
        if hit is not None and hit[0].eq(x): return hit[1]
        out = set(); seen = set()

        def rec(y):
            if y.get_id() in seen: return
            seen.add(y.get_id())
            if is_const(y) and y.decl().kind() == Z3_OP_UNINTERPRETED: out.add(y.get_id())
            elif is_app(y):
                for c in y.children(): rec(c)
        rec(x)
        r = frozenset(out); Engine._fvm[k] = (x, r)
        return r

    def feasible(self, st, extra=None):
        c0 = simplify(extra) if extra is not None else BoolVal(True)
        if is_true(c0): return True
        if is_false(c0): return False
        vs = set(self.fv(c0)); rel = []
        pcs = [(p, self.fv(p)) for p in st.pc]
        changed = True; used = [False] * len(pcs)
        while changed:
            changed = False
            for n, (p, pv) in enumerate(pcs):
                if not used[n] and (pv & vs):
                    used[n] = True; rel.append(p); vs |= pv; changed = True
        c = simplify(And(*(rel + [c0])))
        if is_true(c): return True
        if is_false(c): return False
        key = c.get_id()
        hit = self._feas.get(key)
        if hit is not None and hit[0].eq(c): return hit[1]
        sol = Solver(); sol.set('timeout', 40); sol.add(c)
        _rr = sol.check()
        r = _rr != unsat
        if _rr == unsat:
            import dual; dual.dump('prune', [c])
        self._feas[key] = (c, r)     # keep c alive: z3 ids are only unique among live terms
        return r

    def split(self, cond, st):
        """-> list of (bool, state)"""
        c = simplify(cond)
        if is_true(c): return [(True, st)]
        if is_false(c): return [(False, st)]
        out = []
        if self.feasible(st, c): out.append((True, st.fork(c)))
        if self.feasible(st, Not(c)): out.append((False, st.fork(Not(c))))
        return out

    def cut(self, st, reason):
        self.cuts.append((list(st.pc), reason))

    def throw_err(self, st, cls, msg=None):
        v = st.alloc(H('err', cls=cls, props={'message': msg} if msg is not None else {}))
        return Br('throw', v, st)

    def is_local(self, name, st):
        return any(name in sc for sc in st.scopes[1:])

    def lookup(self, name, st):
        for sc in reversed(st.scopes[1:]):
            if name in sc: return sc[name]
        msc = st.scopes[0]
        if name in msc: return msc[name]
        if name in TABLES:
            tmp = St(list(st.pc), [msc], st.heap, st.nid)
            v = tmp.alloc(H('arr', items=[JV.num(dbl(float(x))) for x in TABLES[name]]))
            st.nid = tmp.nid; msc[name] = v
            return v
        if name in self.vardefs:
            tmp = St(list(st.pc), [msc], st.heap, st.nid)
            br = self.ev(self.vardefs[name], tmp)
            if len(br) != 1 or br[0].k != 'v': raise Unsupported('module const is not simple: ' + name)
            st.nid = br[0].st.nid; st.heap.update(br[0].st.heap)
            msc[name] = br[0].v
            return br[0].v
        if name == 'process' and 'process' not in self.vardefs:     # ASSUMPTION (listed): no environment variables are set
            tmp = St(list(st.pc), [msc], st.heap, st.nid)
            env = tmp.alloc(H('obj', props={}))
            v = tmp.alloc(H('obj', props={'env': env}))
            st.nid = tmp.nid; msc[name] = v
            return v
        return None

    def setvar(self, name, v, st):
        for sc in reversed(st.scopes[1:]):
            if name in sc: sc[name] = v; return
        if name in st.scopes[0] or name in self.vardefs: st.scopes[0][name] = v; return
        st.scopes[0][name] = v   # sloppy: implicit global

    def declare(self, name, v, st): st.scopes[-1][name] = v

    # ---------------- state merging
    def mergeable(self, a, b):
        if len(a.scopes) != len(b.scopes) or a.nid != b.nid: return False
        for sa, sb in zip(a.scopes, b.scopes):
            if sa.keys() != sb.keys(): return False
        if a.heap.keys() != b.heap.keys(): return False
        for k in a.heap:
            ha, hb = a.heap[k], b.heap[k]
            if ha.kind != hb.kind or ha.cls != hb.cls or len(ha.items) != len(hb.items) or ha.props.keys() != hb.props.keys(): return False
            for x, y in zip(ha.items, hb.items):
                if not x.eq(y) and (heap_id(x) is not None or heap_id(y) is not None): return False
            for kk in ha.props:
                x, y = ha.props[kk], hb.props[kk]
                if x is not None and y is not None and not x.eq(y) and (heap_id(x) is not None or heap_id(y) is not None): return False
        for sa, sb in zip(a.scopes, b.scopes):
            for kk in sa:
                x, y = sa[kk], sb[kk]
                if not x.eq(y) and (heap_id(x) is not None or heap_id(y) is not None): return False
        return True

    def mv(self, c, x, y):
        if x is None or y is None: return x
        if x.eq(y): return x
        tx, ty = tag(x), tag(y)
        if tx == ty == 'num': return JV.num(ITE(c, JV.n(x), JV.n(y)))
        if tx == ty == 'str': return JV.str(ITE(c, JV.s(x), JV.s(y)))
        if tx == ty == 'bool': return JV.bool(ITE(c, JV.b(x), JV.b(y)))
        return If(c, x, y)

    def merge2(self, a, b):
        i = 0
        while i < len(a.pc) and i < len(b.pc) and a.pc[i].eq(b.pc[i]): i += 1
        ra, rb = a.pc[i:], b.pc[i:]
        ca = And(*ra) if ra else BoolVal(True)
        cb = And(*rb) if rb else BoolVal(True)
        n = a.fork()
        n.pc = a.pc[:i] + [simplify(Or(ca, cb))]
        for sa, sb, sn in zip(a.scopes, b.scopes, n.scopes):
            for k in sa: sn[k] = self.mv(ca, sa[k], sb[k])
        for k in n.heap:
            ha, hb, hn = a.heap[k], b.heap[k], n.heap[k]
            hn.items = [self.mv(ca, x, y) for x, y in zip(ha.items, hb.items)]
            hn.props = {kk: self.mv(ca, ha.props[kk], hb.props[kk]) for kk in ha.props}
        return n

    def merge(self, sts):
        if len(sts) <= 1: return sts
        sts = list(sts); out = []
        while sts:
            cur = sts.pop(0); rest = []
            for o in sts:
                if self.mergeable(cur, o): cur = self.merge2(cur, o)
                else: rest.append(o)
            out.append(cur); sts = rest
        return out

    # ---------------- expressions
    def ev(self, e, st):
        self.steps += 1
        if self.steps > 400000: raise Unsupported('step limit')
        if DEADLINE[0] is not None and self.steps % 50 == 0 and _time.time() > DEADLINE[0]: raise Unsupported('time limit')
        k = e[0]
        f = getattr(self, 'e_' + k.replace('-', '_').replace('.', '_'), None)
        if f is None: raise Unsupported('expr ' + k)
        return f(e, st)

    def V(self, v, st): return [Br('v', v, st)]

    def bind(self, brs, f):
        out = []
        for b in brs:
            if b.k == 'v': out += f(b.v, b.st)
            else: out.append(b)
        if len(out) > self.maxstates * 4: raise Unsupported('too many paths')
        return out

    def e_num(self, e, st): return self.V(JV.num(dbl(e[1])), st)
    def e_str(self, e, st): return self.V(sv(e[1]), st)
    def e_bool(self, e, st): return self.V(bv(e[1]), st)
    def e_null(self, e, st): return self.V(NULL, st)
    def e_undef(self, e, st): return self.V(UNDEF, st)
    def e_paren(self, e, st): return self.ev(e[1], st)

    def e_tpl(self, e, st):
        strs, es = e[1], e[2]

        def go(i, acc, st):
            if i == len(es): return self.V(JV.str(Concat(acc, S(strs[i])) if strs[i] else acc), st)
            return self.bind(self.ev(es[i], st), lambda v, s: go(i + 1, Concat(acc, S(strs[i]), to_str(to_prim(v))) if strs[i] else Concat(acc, to_str(to_prim(v))), s))
        return go(0, Empty(SEQ), st)

    def e_var(self, e, st):
        n = e[1]
        if n == 'undefined': return self.V(UNDEF, st)
        v = self.lookup(n, st)
        if v is not None: return self.V(v, st)
        if n in self.math_alias and self.math_alias[n] in ('PI', 'E', 'LN2', 'LN10', 'SQRT2'): return self.static_get('Math', ['str', self.math_alias[n]], st)
        if n == 'NaN': return self.V(JV.num(NAN), st)
        if n == 'Infinity': return self.V(JV.num(PINF), st)
        if n in ('process', 'global', 'globalThis', 'window', 'self', 'navigator', 'document'): return self.V(JV.obj(IntVal(OPAQ0 + 1000 + len(n))), st)
        if n in self.fndefs: raise Unsupported('function value ' + n)
        raise Unsupported('free variable ' + n)

    def eval_list(self, es, st, k):
        def go(i, acc, st):
            if i == len(es): return k(acc, st)
            return self.bind(self.ev(es[i], st), lambda v, s: go(i + 1, acc + [v], s))
        return go(0, [], st)

    def e_un(self, e, st):
        op = e[1]
        if op == 'typeof' and e[2][0] == 'var' and self.lookup(e[2][1], st) is None and e[2][1] not in self.fndefs and e[2][1] not in ('NaN', 'Infinity', 'undefined'):
            raise Unsupported('typeof free var')

        def f(v, s):
            if op == 'neg': return self.V(JV.num(fpNeg(to_num(v))), s)
            if op == 'pos': return self.V(JV.num(to_num(v)), s)
            if op == 'not': return self.V(JV.bool(Not(truthy(v))), s)
            if op == 'bitnot': return self.V(JV.num(sbv32_to_f(~to_int32(to_num(v)))), s)
            if op == 'typeof': return self.V(typeof(v), s)
            if op == 'void': return self.V(UNDEF, s)
            raise Unsupported('un ' + op)
        return self.bind(self.ev(e[2], st), f)

    def binop(self, op, a, b):
        if op == 'add': return jv_add(a, b)
        if op in ('sub', 'mul', 'div', 'mod', 'pow'):
            x, y = to_num(a), to_num(b)
            if op == 'sub': return JV.num(fpSub(RNE_, x, y))
            if op == 'mul': return JV.num(fpMul(RNE_, x, y))
            if op == 'div': return JV.num(fpDiv(RNE_, x, y))
            if op == 'mod': return JV.num(fmod(x, y))
            return JV.num(uf('pow', F64, F64, F64)(x, y))
        if op in ('band', 'bor', 'bxor', 'shl', 'shr', 'ushr'):
            x, y = to_int32(to_num(a)), to_int32(to_num(b))
            if op == 'band': return JV.num(sbv32_to_f(x & y))
            if op == 'bor': return JV.num(sbv32_to_f(x | y))
            if op == 'bxor': return JV.num(sbv32_to_f(x ^ y))
            sh = y & BitVecVal(31, 32)
            if op == 'shl': return JV.num(sbv32_to_f(x << sh))
            if op == 'shr': return JV.num(sbv32_to_f(x >> sh))
            return JV.num(ubv32_to_f(LShR(x, sh)))
        if op in ('lt', 'le', 'gt', 'ge'): return JV.bool(jv_cmp(op, a, b))
        if op == 'seq': return JV.bool(jv_seq(a, b))
        if op == 'sne': return JV.bool(Not(jv_seq(a, b)))
        if op == 'leq': return JV.bool(jv_leq(a, b))
        if op == 'lne': return JV.bool(Not(jv_leq(a, b)))
        raise Unsupported('bin ' + op)

    def e_bin(self, e, st):
        op = e[1]
        if op in ('in', 'instanceof'): raise Unsupported('bin ' + op)
        return self.bind(self.ev(e[2], st), lambda a, s1: self.bind(self.ev(e[3], s1), lambda b, s2: self.V(self.binop(op, a, b), s2)))

    def e_and(self, e, st):
        def f(a, s):
            res = []
            for t, s2 in self.split(truthy(a), s):
                res += self.ev(e[2], s2) if t else self.V(a, s2)
            return res
        return self.bind(self.ev(e[1], st), f)

    def e_or(self, e, st):
        def f(a, s):
            res = []
            for t, s2 in self.split(truthy(a), s):
                res += self.V(a, s2) if t else self.ev(e[2], s2)
            return res
        return self.bind(self.ev(e[1], st), f)

    def e_nullish(self, e, st):
        def f(a, s):
            res = []
            for t, s2 in self.split(Or(JV.is_undef(a), JV.is_null(a)), s):
                res += self.ev(e[2], s2) if t else self.V(a, s2)
            return res
        return self.bind(self.ev(e[1], st), f)

    def e_cond(self, e, st):
        def f(c, s):
            res = []
            for t, s2 in self.split(truthy(c), s):
                res += self.ev(e[2] if t else e[3], s2)
            return res
        return self.bind(self.ev(e[1], st), f)

    def e_seq(self, e, st):
        def go(i, st):
            if i == len(e[1]) - 1: return self.ev(e[1][i], st)
            return self.bind(self.ev(e[1][i], st), lambda v, s: go(i + 1, s))
        return go(0, st)

    def e_opt_chain(self, e, st):
        return [Br('v', UNDEF, b.st) if b.k == 'sc' else b for b in self.ev(e[1], st)]

    def e_this(self, e, st): raise Unsupported('this')
    def e_args(self, e, st): raise Unsupported('arguments')
    def e_regex(self, e, st):
        # P2: a regex value = heap object with its source and flags; matching is a pure unknown function of (source, flags, string)
        return self.V(st.alloc(H('rx', props={'src': sv(e[1]), 'flags': sv(e[2] if len(e) > 2 and e[2] else '')})), st)
    def e_fn(self, e, st): raise Unsupported('closure value')

    def e_arr(self, e, st):
        items = e[1]
        for it in items:
            if it[0] in ('spread', 'hole'): raise Unsupported('array ' + it[0])

        def k(vals, s):
            return self.V(s.alloc(H('arr', items=list(vals))), s)
        return self.eval_list(items, st, k)

    def e_obj(self, e, st):
        props = e[1]
        keys = []
        for p in props:
            if p[0] != 'kv': raise Unsupported('object member ' + p[0])
            if p[1][0] != 'str': raise Unsupported('computed key')
            if p[1][1] == '__proto__': raise Unsupported('__proto__')
            keys.append(p[1][1])

        def k(vals, s):
            d = {}
            for kk, v in zip(keys, vals): d.pop(kk, None); d[kk] = v
            return self.V(s.alloc(H('obj', props=d)), s)
        return self.eval_list([p[2] for p in props], st, k)

    # --- member access
    def prop_key(self, kv):
        t = tag(kv)
        if t == 'str':
            c = self.seq_const(JV.s(kv))
            return ('s', c) if c is not None else None
        if t == 'num': return ('n', simplify(JV.n(kv)))
        return None

    def seq_const(self, s):
        """python string of a concrete Seq expression, else None"""
        s = simplify(s)
        units = []

        def rec(x):
            if is_app(x) and x.decl().kind() == Z3_OP_SEQ_EMPTY: return True
            if is_app(x) and x.decl().kind() == Z3_OP_SEQ_UNIT:
                a = simplify(x.arg(0))
                if is_bv_value(a): units.append(a.as_long()); return True
                return False
            if is_app(x) and x.decl().kind() == Z3_OP_SEQ_CONCAT: return all(rec(c) for c in x.children())
            return False
        if not rec(s): return None
        return bytes(b for u in units for b in (u & 255, u >> 8)).decode('utf-16-le', 'surrogatepass')

    def num_const(self, n):
        n = simplify(n)
        if is_fp_value(n) and not n.isNaN() and not n.isInf():
            return float(n.as_string()) if False else self.fp_to_py(n)
        return None

    def fp_to_py(self, n):
        import struct
        bits = simplify(fpToIEEEBV(n)).as_long()
        return struct.unpack('<d', struct.pack('<Q', bits))[0]

    def e_get(self, e, st):
        opt = e[3] if len(e) > 3 else False

        def f(o, s):
            return self.bind(self.ev(e[2], s), lambda k, s2: self.get_member(o, k, s2, opt))
        if e[1][0] == 'var' and e[1][1] in ('Math', 'Number') and self.lookup(e[1][1], st) is None:
            return self.static_get(e[1][1], e[2], st)
        return self.bind(self.ev(e[1], st), f)

    def static_get(self, ns, ke, st):
        if ke[0] != 'str': raise Unsupported('static member')
        k = ke[1]
        import math
        tab = {('Math', 'PI'): math.pi, ('Math', 'E'): math.e, ('Math', 'LN2'): math.log(2), ('Math', 'LN10'): math.log(10), ('Math', 'SQRT2'): math.sqrt(2),
               ('Number', 'MAX_SAFE_INTEGER'): 9007199254740991.0, ('Number', 'MIN_SAFE_INTEGER'): -9007199254740991.0, ('Number', 'EPSILON'): 2.0 ** -52,
               ('Number', 'MAX_VALUE'): 1.7976931348623157e308, ('Number', 'MIN_VALUE'): 5e-324}
        if (ns, k) in tab: return self.V(JV.num(dbl(tab[(ns, k)])), st)
        if (ns, k) == ('Number', 'POSITIVE_INFINITY'): return self.V(JV.num(PINF), st)
        if (ns, k) == ('Number', 'NEGATIVE_INFINITY'): return self.V(JV.num(NINF), st)
        if (ns, k) == ('Number', 'NaN'): return self.V(JV.num(NAN), st)
        raise Unsupported('static get %s.%s' % (ns, k))

    def get_member(self, o, k, st, opt=False):
        t = tag(o)
        if opt:
            res = []
            for isn, s2 in self.split(Or(JV.is_undef(o), JV.is_null(o)), st):
                if isn: res.append(Br('sc', UNDEF, s2))
                else: res += self.get_member(o, k, s2, False)
            return res
        if t in ('undef', 'null'):
            return [self.throw_err(st, 'TypeError')]
        if t is None:
            res = []
            for cond, nm in ((Or(JV.is_undef(o), JV.is_null(o)), 'nul'), (JV.is_str(o), 'str'), (JV.is_obj(o), 'obj'), (Or(JV.is_num(o), JV.is_bool(o)), 'prim')):
                for tt, s2 in self.split(cond, st):
                    if not tt: continue
                    if nm == 'nul': res.append(self.throw_err(s2, 'TypeError'))
                    elif nm == 'str': res += self.get_member(JV.str(JV.s(o)), k, s2)
                    elif nm == 'obj': res += self.get_member(JV.obj(JV.o(o)), k, s2)
                    else:
                        pk = self.prop_key(k)
                        if pk is None or pk[0] == 's' and pk[1] in ('constructor', 'toString', 'valueOf', 'toFixed', 'toLocaleString', 'hasOwnProperty', '__proto__', 'toPrecision', 'toExponential'):
                            raise Unsupported('member of number/bool')
                        res.append(Br('v', UNDEF, s2))
            return res
        pk = self.prop_key(k)
        if t == 'str':
            s = JV.s(o)
            if pk is not None and pk[0] == 's':
                if pk[1] == 'length': return self.V(JV.num(int_to_f(Length(s))), st)
                if pk[1] in PROTO_NAMES or pk[1].isdigit(): raise Unsupported('string member ' + pk[1])
                return self.V(UNDEF, st)
            if pk is not None and pk[0] == 'n': return self.V(self._str_idx_val(s, pk[1]), st)
            return self.V(self.str_index_dyn(s, k), st)
        if t in ('num', 'bool'):
            if pk is not None and pk[0] == 's' and pk[1] not in ('constructor', 'toString', 'valueOf', 'toFixed', 'toLocaleString', 'hasOwnProperty', '__proto__'): return self.V(UNDEF, st)
            raise Unsupported('member of number/bool')
        # object
        hid = heap_id(o)
        if hid is not None and hid in st.heap:
            h = st.heap[hid]
            if h.kind == 'arr':
                if pk is not None and pk[0] == 's':
                    if pk[1] == 'length': return self.V(JV.num(dbl(float(len(h.items)))), st)
                    raise Unsupported('array member ' + pk[1])
                return self.V(self.arr_index(h, k), st)
            if pk is None or pk[0] != 's': raise Unsupported('object with dynamic key')
            if pk[1] in h.props: return self.V(h.props[pk[1]], st)
            if pk[1] in ('toString', 'valueOf', 'hasOwnProperty', 'constructor', '__proto__', 'isPrototypeOf', 'propertyIsEnumerable', 'toLocaleString'):
                raise Unsupported('inherited member ' + pk[1])
            if h.kind == 'err' and pk[1] in ('message', 'name', 'stack'): raise Unsupported('error member ' + pk[1])
            return self.V(UNDEF, st)
        if hid is not None and hid >= 2_000_000 and hid < OPAQ0: raise Unsupported('function member')
        # opaque outside value: pure unknown read
        if pk is not None and pk[0] == 's':
            return self.V(uf('oget', IntSort(), SEQ, JV)(JV.o(o), S(pk[1])), st)
        if pk is not None and pk[0] == 'n':
            return self.V(uf('ogeti', IntSort(), F64, JV)(JV.o(o), pk[1]), st)
        return self.V(uf('ogetk', IntSort(), JV, JV)(JV.o(o), k), st)

    def _str_idx_val(self, s, n):
        ok, fin = in_range_i(n, Length(s))
        return If(And(is_int(n), ok), JV.str(SubSeq(s, fin, 1)), UNDEF)

    def str_index_dyn(self, s, k):
        tk = tag(k)
        if tk == 'num': return self._str_idx_val(s, JV.n(k))
        raise Unsupported('string with dynamic key')

    def arr_index(self, h, k):
        tk = tag(k)
        if tk != 'num': raise Unsupported('array with non-number key')
        n = JV.n(k)
        nc = simplify(n)
        if is_fp_value(nc):           # concrete index: direct
            pyv = self.fp_to_py(nc)
            if pyv is not None and pyv == pyv and pyv not in (float('inf'), float('-inf')) and pyv == int(pyv) and 0 <= pyv < len(h.items): return h.items[int(pyv)]
            return UNDEF
        if len(h.items) >= 8:
            vals = [simplify(JV.n(x)) if tag(x) == 'num' else None for x in h.items]
            if all(v is not None and is_fp_value(v) for v in vals):
                # constant numeric table: a balanced decision tree over the bits of the index (small for the solver) instead of a chain of 256 float equalities
                N = len(vals); k_bits = max(1, (N - 1).bit_length())
                ok = And(is_int(n), fpGEQ(n, ZERO), fpLT(n, dbl(float(N))))
                ib = fpToSBV(RTZ_, If(ok, n, ZERO), BitVecSort(64))
                def tree(lo, size, bit):
                    if size == 1: return vals[min(lo, N - 1)]
                    half = size // 2
                    return If(Extract(bit, bit, ib) == BitVecVal(1, 1), tree(lo + half, half, bit - 1), tree(lo, half, bit - 1))
                return If(ok, JV.num(tree(0, 1 << k_bits, k_bits - 1)), UNDEF)
        res = UNDEF
        for i in range(len(h.items) - 1, -1, -1):
            res = If(fpEQ(n, dbl(float(i))), h.items[i], res)
        return simplify(res) if len(h.items) < 40 else res

    # --- assignment
    def e_assign(self, e, st):
        op, tg, rhs = e[1], e[2], e[3]
        if tg[0] == 'var':
            name = tg[1]
            if op == '=':
                return self.bind(self.ev(rhs, st), lambda v, s: (self.setvar(name, v, s), self.V(v, s))[1])
            cur = self.ev(tg, st)
            if op in ('&&=', '||=', '??='):
                def f(a, s):
                    res = []
                    cond = truthy(a) if op != '??=' else Not(Or(JV.is_undef(a), JV.is_null(a)))
                    for t, s2 in self.split(cond, s):
                        keep = t if op == '||=' or op == '??=' else not t
                        keep = (t if op in ('||=', '??=') else (not t))
                        if keep: res += self.V(a, s2)
                        else: res += self.bind(self.ev(rhs, s2), lambda v, s3: (self.setvar(name, v, s3), self.V(v, s3))[1])
                    return res
                # for ||= and ??= : assign when falsy/nullish; &&= : assign when truthy
                def f2(a, s):
                    res = []
                    cond = truthy(a) if op != '??=' else Not(Or(JV.is_undef(a), JV.is_null(a)))
                    for t, s2 in self.split(cond, s):
                        assign = (t if op == '&&=' else (not t))
                        if assign: res += self.bind(self.ev(rhs, s2), lambda v, s3: (self.setvar(name, v, s3), self.V(v, s3))[1])
                        else: res += self.V(a, s2)
                    return res
                return self.bind(cur, f2)
            bop = {'+=': 'add', '-=': 'sub', '*=': 'mul', '/=': 'div', '%=': 'mod', '**=': 'pow', '&=': 'band', '|=': 'bor', '^=': 'bxor', '<<=': 'shl', '>>=': 'shr', '>>>=': 'ushr'}[op]
            return self.bind(cur, lambda a, s1: self.bind(self.ev(rhs, s1), lambda b, s2: (lambda v: (self.setvar(name, v, s2), self.V(v, s2))[1])(self.binop(bop, a, b))))
        if tg[0] == 'get':
            if op not in ('=', '+=', '-=', '*=', '/=', '|=', '&=', '^='): raise Unsupported('member assign ' + op)

            def f(o, s1):
                return self.bind(self.ev(tg[2], s1), lambda k, s2: self.bind(self.ev(rhs, s2), lambda v, s3: self.member_set(o, k, v, s3, op)))
            return self.bind(self.ev(tg[1], st), f)
        raise Unsupported('assign target ' + tg[0])

    def member_set(self, o, k, v, st, op='='):
        t = tag(o)
        hid = heap_id(o)
        if hid is None or hid not in st.heap:
            if t in ('undef', 'null'): return [self.throw_err(st, 'TypeError')]
            raise Unsupported('write to outside object')
        h = st.heap[hid]
        pk = self.prop_key(k)
        if pk is None: raise Unsupported('write with dynamic key')
        if op != '=':
            raise Unsupported('compound member assign')
        if h.kind == 'arr':
            if pk[0] == 'n':
                i = self.num_const(pk[1])
                if i is None or i != int(i) or i < 0 or i > len(h.items): raise Unsupported('array write index')
                i = int(i)
                if i == len(h.items): h.items.append(v)
                else: h.items[i] = v
                return self.V(v, st)
            raise Unsupported('array write')
        if pk[0] == 'n': pk = ('s', str(int(self.num_const(pk[1]))) if self.num_const(pk[1]) is not None else None)
        if pk[1] is None: raise Unsupported('write key')
        h.props[pk[1]] = v
        return self.V(v, st)

    def e_update(self, e, st):
        op, prefix, tg = e[1], e[2], e[3]
        d = 1.0 if op == '++' else -1.0
        if tg[0] == 'var':
            name = tg[1]

            def f(a, s):
                old = JV.num(to_num(a)); new = JV.num(fpAdd(RNE_, to_num(a), dbl(d)))
                self.setvar(name, new, s)
                return self.V(new if prefix else old, s)
            return self.bind(self.ev(tg, st), f)
        if tg[0] == 'get':
            def f(o, s1):
                def g(k, s2):
                    return self.bind(self.get_member(o, k, s2), lambda a, s3: (lambda old, new: self.bind(self.member_set(o, k, new, s3), lambda _v, s4: self.V(new if prefix else old, s4)))(JV.num(to_num(a)), JV.num(fpAdd(RNE_, to_num(a), dbl(d)))))
                return self.bind(self.ev(tg[2], s1), g)
            return self.bind(self.ev(tg[1], st), f)
        raise Unsupported('update target')

    # --- calls
    def e_new(self, e, st):
        callee, args = e[1], e[2]
        if callee[0] == 'var' and callee[1] in ('Error', 'TypeError', 'RangeError', 'SyntaxError', 'ReferenceError') and self.lookup(callee[1], st) is None:
            def k(vals, s):
                if len(vals) == 0: return self.V(s.alloc(H('err', cls=callee[1], props={'message': sv('')})), s)
                m = vals[0]
                msg = UNDEF
                tm = tag(m)
                msg = m if tm == 'undef' else JV.str(to_str(to_prim(m)))
                p = {} if tm == 'undef' else {'message': msg}
                return self.V(s.alloc(H('err', cls=callee[1], props=p)), s)
            for a in args:
                if a[0] == 'spread': raise Unsupported('spread arg')
            return self.eval_list(args, st, k)
        if callee[0] == 'var' and callee[1] == 'RegExp' and self.lookup('RegExp', st) is None and 1 <= len(args) <= 2:
            def k2(vals, s):
                src = vals[0]; fl = vals[1] if len(vals) > 1 else sv('')
                if tag(src) != 'str' or tag(fl) != 'str':
                    if tag(src) is None and tag(fl) in ('str', None): pass
                    else: raise Unsupported('new RegExp with non-string args')
                return self.V(s.alloc(H('rx', props={'src': JV.str(to_str(to_prim(src))), 'flags': JV.str(to_str(to_prim(fl))) if len(vals) > 1 else sv('')})), s)
            return self.eval_list(args, st, k2)
        if callee[0] == 'var' and callee[1] == 'Date' and self.lookup('Date', st) is None and len(args) <= 1:
            def kd(vals, s):
                if not vals: return self.V(s.alloc(H('date', props={'ms': JV.num(NOW_MS)})), s)
                v = vals[0]; hv = heap_id(v)
                if hv is not None and hv in s.heap and s.heap[hv].kind == 'date': return self.V(s.alloc(H('date', props={'ms': s.heap[hv].props['ms']})), s)
                if tag(v) == 'num': return self.V(s.alloc(H('date', props={'ms': JV.num(timeclip(JV.n(v)))})), s)
                raise Unsupported('new Date of non-number')
            return self.eval_list(args, st, kd)
        raise Unsupported('new ' + (callee[1] if callee[0] == 'var' else callee[0]))

    def e_call(self, e, st):
        callee, args = e[1], e[2]
        opt = e[3] if len(e) > 3 else False
        for a in args:
            if a[0] == 'spread': raise Unsupported('spread arg')
        if callee[0] != 'var': raise Unsupported('call of expression ' + callee[0])
        name = callee[1]
        if self.is_local(name, st): raise Unsupported('call of local value ' + name)
        if name in self.math_alias and name not in self.fndefs:
            return self.eval_list(args, st, lambda vals, s: self.static_call('Math', self.math_alias[name], vals, s))
        if name in self.fndefs:
            return self.eval_list(args, st, lambda vals, s: self.call_fn(self.fndefs[name], vals, s, name))
        if name in ('String', 'Number', 'Boolean', 'parseInt', 'parseFloat', 'isNaN', 'isFinite'):
            return self.eval_list(args, st, lambda vals, s: self.V(self.global_fn(name, vals), s))
        if name == 'require': raise Unsupported('require call')
        raise Unsupported('call of free function ' + name)

    def global_fn(self, name, vals):
        a = vals[0] if vals else UNDEF
        if name == 'String': return JV.str(to_str(to_prim(a))) if vals else sv('')
        if name == 'Number': return JV.num(to_num(a)) if vals else JV.num(ZERO)
        if name == 'Boolean': return JV.bool(truthy(a))
        if name == 'isNaN': return JV.bool(fpIsNaN(to_num(a)))
        if name == 'isFinite': x = to_num(a); return JV.bool(Not(Or(fpIsNaN(x), fpIsInf(x))))
        if name == 'parseFloat': return JV.num(uf('parseFloat', SEQ, F64)(to_str(to_prim(a))))
        if name == 'parseInt':
            cs = const_str(to_str(to_prim(a)))
            if cs is not None and len(vals) == 1: return JV.num(dbl(py_parse_int(cs)))
            if len(vals) > 1: return JV.num(uf('parseInt2', SEQ, JV, F64)(to_str(to_prim(a)), vals[1]))
            return JV.num(uf('parseInt', SEQ, F64)(to_str(to_prim(a))))
        raise Unsupported('global ' + name)

    def call_fn(self, fn, vals, st, name=None):
        spec = getattr(self, 'summ', {}).get(name)
        if spec is not None and len(vals) == len(spec['args']) and name != getattr(self, 'entry_name', None):
            v = summary_value(spec, vals, st, getattr(self, 'is_rust', False))
            if v is not None:
                if name not in SUMM_USED: SUMM_USED.append(name)
                return [Br('v', v, st)]
        d = self._depth
        if d >= self.maxdepth:
            self.cut(st, 'recursion-depth'); return []
        for p in fn['params']:
            if p.get('rest') or p['pat'][0] != 'pvar': raise Unsupported('param pattern')
        saved = st.scopes
        st.scopes = [saved[0], {}]
        states = [st]
        for i, p in enumerate(fn['params']):
            nxt = []
            for s in states:
                v = vals[i] if i < len(vals) else UNDEF
                if p.get('def') is None:
                    s.scopes[1][p['pat'][1]] = v; nxt.append(s); continue
                for t, s2 in self.split(JV.is_undef(v), s):
                    if not t:
                        s2.scopes[1][p['pat'][1]] = v; nxt.append(s2)
                    else:
                        r = self.ev(p['def'], s2)
                        for b in r:
                            if b.k != 'v': raise Unsupported('param default throws')
                            b.st.scopes[1][p['pat'][1]] = b.v; nxt.append(b.st)
            states = nxt
        self._depth = d + 1

        def restore(x):
            x.scopes = [x.scopes[0]] + [dict(q) for q in saved[1:]]
        try:
            res = []
            for s in states:
                if fn.get('exprBody'):
                    brs = self.ev(fn['body'], s)
                    for b in brs: restore(b.st)
                    res += brs; continue
                self.hoist(fn['body'], s.scopes[1])
                normal, outs = self.exl(fn['body'], [s])
                for st2 in normal:
                    restore(st2); res.append(Br('v', UNDEF, st2))
                for o in outs:
                    restore(o.st)
                    if o.k == 'ret': res.append(Br('v', o.v, o.st))
                    elif o.k == 'throw': res.append(Br('throw', o.v, o.st))
                    else: raise Unsupported('stray ' + o.k)
            return res
        finally:
            self._depth = d

    def hoist(self, body, frame):
        def walk(s):
            if not isinstance(s, list) or not s: return
            k = s[0]
            if k == 'var':
                for n in pat_names(s[1]): frame.setdefault(n, UNDEF)
            elif k == 'multi':
                for x in s[1]: walk(x)
            elif k in ('if',):
                walk(s[2]); walk(s[3]) if len(s) > 3 and s[3] else None
            elif k == 'block':
                for x in s[1]: walk(x)
            elif k in ('while',): walk(s[2])
            elif k == 'dowhile': walk(s[1])
            elif k == 'for':
                walk(s[1]) if s[1] else None; walk(s[4])
            elif k in ('forof', 'forin'):
                if s[1] == 'var':
                    for n in pat_names(s[2]): frame.setdefault(n, UNDEF)
                walk(s[4])
            elif k == 'label': walk(s[2])
            elif k == 'try':
                for x in s[1]: walk(x)
                if s[3]:
                    for x in s[3]: walk(x)
                if len(s) > 4 and s[4]:
                    for x in s[4]: walk(x)
            elif k == 'switch':
                for c in s[2]:
                    for x in c[1]: walk(x)
        for s in body: walk(s)

    def e_mcall(self, e, st):
        recv, name, args = e[1], e[2], e[3]
        opt = e[4] if len(e) > 4 else False
        for a in args:
            if a[0] == 'spread': raise Unsupported('spread arg')
        if not isinstance(name, str): raise Unsupported('computed method')
        if recv[0] == 'var' and recv[1] in ('Math', 'Number', 'String', 'Array', 'Object', 'JSON', 'Date') and self.lookup(recv[1], st) is None:
            return self.eval_list(args, st, lambda vals, s: self.static_call(recv[1], name, vals, s))
        if recv[0] == 'regex':
            if name != 'test' or any(c in recv[2] for c in 'gy'): raise Unsupported('regex method ' + name)
            return self.eval_list(args, st, lambda vals, s: self.V(JV.bool(uf('rx_%s_%s' % (recv[1], recv[2]), SEQ, BoolSort())(to_str(to_prim(vals[0])))), s))

        if name == 'reduce' and len(args) == 2 and args[0][0] == 'fn' and not opt:
            fdef = args[0][1]

            def fr(r, s):
                hid = heap_id(r)
                if hid is None or hid not in s.heap or s.heap[hid].kind != 'arr': raise Unsupported('reduce on a non-array')
                items = list(s.heap[hid].items)

                def run(acc, s2):
                    states = [(acc, s2)]; out = []
                    for idx, it in enumerate(items):
                        nxt = []
                        for a, sx in states:
                            for b in self.call_fn(fdef, [a, it, JV.num(dbl(float(idx))), r], sx, None):
                                if b.k == 'v': nxt.append((b.v, b.st))
                                else: out.append(b)
                        states = nxt
                        if len(states) > self.maxstates: raise Unsupported('too many states in reduce')
                    return out + [Br('v', a, sx) for a, sx in states]
                return self.bind(self.ev(args[1], s), run)
            return self.bind(self.ev(recv, st), fr)

        def f(r, s):
            return self.eval_list(args, s, lambda vals, s2: self.method(r, name, vals, s2, opt, args))
        return self.bind(self.ev(recv, st), f)

    def static_call(self, ns, name, vals, st):
        a = vals[0] if vals else UNDEF
        x = lambda i=0: to_num(vals[i] if i < len(vals) else UNDEF)
        if ns == 'Math':
            one = {'floor': lambda v: fpRoundToIntegral(RTN_, v), 'ceil': lambda v: fpRoundToIntegral(RTP_, v), 'trunc': lambda v: fpRoundToIntegral(RTZ_, v),
                   'abs': fpAbs, 'round': js_round, 'sign': js_sign, 'sqrt': lambda v: fpSqrt(RNE_, v)}
            if name in one: return self.V(JV.num(one[name](x())), st)
            if name in ('min', 'max'):
                if not vals: return self.V(JV.num(PINF if name == 'min' else NINF), st)
                acc = x(0)
                for i in range(1, len(vals)): acc = (js_min if name == 'min' else js_max)(acc, x(i))
                return self.V(JV.num(acc), st)
            if name in ('exp', 'log', 'sin', 'cos', 'tan', 'asin', 'acos', 'atan', 'log2', 'log10', 'cbrt', 'sinh', 'cosh', 'tanh', 'expm1', 'log1p', 'atan2', 'pow', 'hypot', 'fround', 'asinh', 'acosh', 'atanh'):
                if name in ('atan2', 'pow', 'hypot'): return self.V(JV.num(uf('math_' + name, F64, F64, F64)(x(0), x(1))), st)
                return self.V(JV.num(uf('math_' + name, F64, F64)(x(0))), st)
            if name == 'imul':
                return self.V(JV.num(sbv32_to_f(to_int32(x(0)) * to_int32(x(1)))), st)
            raise Unsupported('Math.' + name)
        if ns == 'Object' and name == 'keys' and len(vals) == 1:
            hid = heap_id(a)
            if hid is not None and hid in st.heap and st.heap[hid].kind == 'obj':
                if any(k.isdigit() for k in st.heap[hid].props): raise Unsupported('Object.keys with integer-like keys')
                return self.V(st.alloc(H('arr', items=[sv(k) for k in st.heap[hid].props])), st)
            raise Unsupported('Object.keys of non-object')
        if ns == 'Number':
            t = tag(a)
            if name == 'isInteger': return self.V(JV.bool(And(JV.is_num(a), is_int(JV.n(a)))) if t is None else JV.bool(is_int(JV.n(a)) if t == 'num' else BoolVal(False)), st)
            if name == 'isSafeInteger':
                def safe(n): return And(is_int(n), fpLEQ(fpAbs(n), dbl(9007199254740991.0)))
                return self.V(JV.bool(And(JV.is_num(a), safe(JV.n(a)))) if t is None else JV.bool(safe(JV.n(a)) if t == 'num' else BoolVal(False)), st)
            if name == 'isNaN': return self.V(JV.bool(And(JV.is_num(a), fpIsNaN(JV.n(a)))) if t is None else JV.bool(fpIsNaN(JV.n(a)) if t == 'num' else BoolVal(False)), st)
            if name == 'isFinite':
                fin = lambda n: Not(Or(fpIsNaN(n), fpIsInf(n)))
                return self.V(JV.bool(And(JV.is_num(a), fin(JV.n(a)))) if t is None else JV.bool(fin(JV.n(a)) if t == 'num' else BoolVal(False)), st)
            if name in ('parseFloat', 'parseInt'): return self.V(self.global_fn(name, vals), st)
            raise Unsupported('Number.' + name)
        if ns == 'String':
            if name == 'fromCharCode':
                if not vals: return self.V(sv(''), st)
                parts = [Unit(Extract(15, 0, to_int32(x(i)))) for i in range(len(vals))]
                return self.V(JV.str(parts[0] if len(parts) == 1 else Concat(*parts)), st)
            raise Unsupported('String.' + name)
        if ns == 'Array':
            if name == 'isArray':
                hid = heap_id(a); t = tag(a)
                if hid is not None and hid in st.heap: return self.V(bv(st.heap[hid].kind == 'arr'), st)
                if t in ('undef', 'null', 'num', 'str', 'bool'): return self.V(bv(False), st)
                if t == 'obj': return self.V(JV.bool(uf('isarr', IntSort(), BoolSort())(JV.o(a))), st)
                return self.V(JV.bool(And(JV.is_obj(a), uf('isarr', IntSort(), BoolSort())(JV.o(a)))), st)
        raise Unsupported('%s.%s' % (ns, name))

    def method(self, r, name, vals, st, opt, argnodes):
        t = tag(r)
        if opt:
            res = []
            for isn, s2 in self.split(Or(JV.is_undef(r), JV.is_null(r)), st):
                if isn: res.append(Br('sc', UNDEF, s2))
                else: res += self.method(r, name, vals, s2, False, argnodes)
            return res
        if t in ('undef', 'null'): return [self.throw_err(st, 'TypeError')]
        if t is None:
            res = []
            for nm, cond in (('nul', Or(JV.is_undef(r), JV.is_null(r))), ('str', JV.is_str(r)), ('obj', JV.is_obj(r)), ('num', JV.is_num(r))):
                for tt, s2 in self.split(cond, st):
                    if not tt: continue
                    if nm == 'nul': res.append(self.throw_err(s2, 'TypeError'))
                    elif nm == 'str': res += self.method(JV.str(JV.s(r)), name, vals, s2, False, argnodes)
                    elif nm == 'obj': res += self.method(JV.obj(JV.o(r)), name, vals, s2, False, argnodes)
                    else:
                        if name == 'toString' and not vals: res.append(Br('v', JV.str(num_to_str(JV.n(r))), s2))
                        else:
                            self.cut(s2, 'domain: method %s on number' % name)
            # booleans: not modelled
            for tt, s2 in self.split(JV.is_bool(r), st):
                if tt: self.cut(s2, 'domain: method %s on boolean' % name)
            return res
        if t == 'str': return self.str_method(JV.s(r), name, vals, st)
        if t == 'num':
            if name == 'toString' and not vals: return self.V(JV.str(num_to_str(JV.n(r))), st)
            if name == 'valueOf' and not vals: return self.V(r, st)
            raise Unsupported('number method ' + name)
        if t == 'bool':
            if name == 'toString' and not vals: return self.V(JV.str(ITE(JV.b(r), S('true'), S('false'))), st)
            raise Unsupported('boolean method ' + name)
        hid = heap_id(r)
        if hid is not None and hid in st.heap: return self.heap_method(hid, name, vals, st)
        if name in MUTATORS: raise Unsupported('mutating method on outside object: ' + name)
        for v in vals:
            if heap_id(v) is not None and heap_id(v) >= LOCAL0 and heap_id(v) < OPAQ0: raise Unsupported('heap value passed to outside method')
        sorts = [IntSort()] + [JV] * len(vals)
        return self.V(uf('ocall_' + name, *(sorts + [JV]))(JV.o(r), *vals), st)

    def rx_of(self, v, st):
        hid = heap_id(v)
        if hid is not None and hid in st.heap and st.heap[hid].kind == 'rx': return st.heap[hid]
        return None

    def rx_global(self, h):
        fl = self.seq_const(JV.s(h.props['flags']))
        if fl is None: raise Unsupported('regex with symbolic flags')
        return ('g' in fl) or ('y' in fl)

    def heap_method(self, hid, name, vals, st):
        h = st.heap[hid]
        if h.kind == 'rx':
            if name == 'test' and len(vals) == 1:
                if self.rx_global(h): raise Unsupported('regex test with g/y flag (lastIndex state)')
                return self.V(JV.bool(uf('rx_test', SEQ, SEQ, SEQ, BoolSort())(JV.s(h.props['src']), JV.s(h.props['flags']), to_str(to_prim(vals[0])))), st)
            if name == 'exec' and len(vals) == 1:
                if self.rx_global(h): raise Unsupported('regex exec with g/y flag (lastIndex state)')
                return self.rx_match_result(h, to_str(to_prim(vals[0])), st)
            raise Unsupported('regex method ' + name)
        if h.kind == 'date':
            if name in ('valueOf', 'getTime') and not vals: return self.V(h.props['ms'], st)
            raise Unsupported('Date method ' + name)
        if h.kind == 'arr':
            if name == 'push':
                h.items.extend(vals); return self.V(JV.num(dbl(float(len(h.items)))), st)
            if name == 'pop':
                if not h.items: return self.V(UNDEF, st)
                return self.V(h.items.pop(), st)
            if name == 'shift':
                if not h.items: return self.V(UNDEF, st)
                return self.V(h.items.pop(0), st)
            if name == 'unshift':
                h.items[0:0] = vals; return self.V(JV.num(dbl(float(len(h.items)))), st)
            if name == 'join':
                sep = S(',') if not vals or tag(vals[0]) == 'undef' else to_str(to_prim(vals[0]))
                parts = []
                for i, it in enumerate(h.items):
                    if i: parts.append(sep)
                    ti = tag(it)
                    if ti in ('undef', 'null'): continue
                    if heap_id(it) is not None and heap_id(it) in st.heap: raise Unsupported('join nested')
                    parts.append(to_str(to_prim(it)))
                return self.V(JV.str(Concat(*parts) if len(parts) > 1 else (parts[0] if parts else Empty(SEQ))), st)
            if name == 'indexOf' and len(vals) == 1:
                res = dbl(-1.0)
                for i in range(len(h.items) - 1, -1, -1): res = If(jv_seq(h.items[i], vals[0]), dbl(float(i)), res)
                return self.V(JV.num(res), st)
            if name == 'includes' and len(vals) == 1:
                return self.V(JV.bool(Or(*[Or(jv_seq(it, vals[0]), And(JV.is_num(it), JV.is_num(vals[0]), fpIsNaN(JV.n(it)), fpIsNaN(JV.n(vals[0])))) for it in h.items]) if h.items else BoolVal(False)), st)
            if name == 'slice':
                cs = [self.num_const(JV.n(v)) if tag(v) == 'num' else None for v in vals]
                n = len(h.items)
                if any(c is None for c in cs) or len(vals) > 2: raise Unsupported('array slice with symbolic bounds')
                a = cs[0] if cs else 0; b = cs[1] if len(cs) > 1 else n
                a = int(a); b = int(b)
                a = max(n + a, 0) if a < 0 else min(a, n); b = max(n + b, 0) if b < 0 else min(b, n)
                return self.V(st.alloc(H('arr', items=h.items[a:b])), st)
            if name == 'concat':
                items = list(h.items)
                for v in vals:
                    i = heap_id(v)
                    if i is not None and i in st.heap and st.heap[i].kind == 'arr': items += st.heap[i].items
                    elif i is not None and i in st.heap: items.append(v)
                    else: items.append(v)
                return self.V(st.alloc(H('arr', items=items)), st)
        raise Unsupported('heap method %s on %s' % (name, h.kind))

    def rx_match_result(self, h, subj, st):
        # a match result is an outside-style value (property reads are pure unknown functions); null when the unknown matcher says no
        ok = uf('rx_exec_ok', SEQ, SEQ, SEQ, BoolSort())(JV.s(h.props['src']), JV.s(h.props['flags']), subj)
        oid = uf('rx_exec_id', SEQ, SEQ, SEQ, IntSort())(JV.s(h.props['src']), JV.s(h.props['flags']), subj)
        return self.V(If(ok, JV.obj(oid + IntVal(OPAQ0 + 7_000_000)), NULL), st)

    def str_method(self, s, name, vals, st):
        if name in ('replace', 'replaceAll', 'match', 'search', 'test', 'split', 'matchAll') and vals and self.rx_of(vals[0], st) is not None:
            h = self.rx_of(vals[0], st)
            if name == 'match':
                if self.rx_global(h):
                    ok = uf('rx_matchg_ok', SEQ, SEQ, SEQ, BoolSort())(JV.s(h.props['src']), JV.s(h.props['flags']), s)
                    oid = uf('rx_matchg_id', SEQ, SEQ, SEQ, IntSort())(JV.s(h.props['src']), JV.s(h.props['flags']), s)
                    return self.V(If(ok, JV.obj(oid + IntVal(OPAQ0 + 8_000_000)), NULL), st)
                return self.rx_match_result(h, s, st)
            if name == 'search':
                return self.V(JV.num(uf('rx_search', SEQ, SEQ, SEQ, F64)(JV.s(h.props['src']), JV.s(h.props['flags']), s)), st)
            if name in ('replace', 'replaceAll') and len(vals) == 2:
                if tag(vals[1]) != 'str': raise Unsupported('regex replace with non-string replacement')
                return self.V(JV.str(uf('rx_replace', SEQ, SEQ, SEQ, SEQ, SEQ)(JV.s(h.props['src']), JV.s(h.props['flags']), s, JV.s(vals[1]))), st)
            raise Unsupported('string method %s with regex' % name)
        a = lambda i: vals[i] if i < len(vals) else UNDEF
        nm = lambda i: to_num(a(i))
        sq = lambda i: to_str(to_prim(a(i)))
        V = lambda x: self.V(x, st)
        isu = lambda i: tag(a(i)) == 'undef' if i < len(vals) else True
        if name == 'charAt': return V(JV.str(s_char_at(s, nm(0))))
        if name == 'charCodeAt': return V(JV.num(s_code_at(s, nm(0))))
        def undef_expr(i):
            if i >= len(vals): return None
            t = tag(vals[i])
            return None if t is not None else JV.is_undef(vals[i])
        if name == 'slice': return V(JV.str(s_slice(s, nm(0), None if isu(1) else nm(1), undef_expr(1))))
        if name == 'substring': return V(JV.str(s_substring(s, nm(0), None if isu(1) else nm(1), undef_expr(1))))
        if name == 'indexOf': return V(JV.num(s_index_of(s, sq(0), None if len(vals) < 2 else nm(1))))
        if name == 'includes':
            if len(vals) > 1: raise Unsupported('includes position')
            return V(JV.bool(Contains(s, sq(0))))
        if name == 'startsWith':
            if len(vals) > 1: raise Unsupported('startsWith position')
            return V(JV.bool(PrefixOf(sq(0), s)))
        if name == 'endsWith':
            if len(vals) > 1: raise Unsupported('endsWith position')
            return V(JV.bool(SuffixOf(sq(0), s)))
        if name in ('toLowerCase', 'toUpperCase', 'trim', 'trimStart', 'trimEnd', 'normalize', 'toLocaleLowerCase', 'toLocaleUpperCase'):
            if vals and name != 'normalize': raise Unsupported(name + ' args')
            if name == 'normalize' and vals: raise Unsupported('normalize args')
            return V(JV.str(uf('str_' + name, SEQ, SEQ)(s)))
        if name == 'concat':
            parts = [s] + [sq(i) for i in range(len(vals))]
            return V(JV.str(Concat(*parts) if len(parts) > 1 else s))
        if name in ('toString', 'valueOf') and not vals: return V(JV.str(s))
        if name == 'repeat':
            c = self.num_const(nm(0)) if tag(a(0)) == 'num' else None
            if c is not None and 0 <= c <= 8 and c == int(c):
                return V(JV.str(Concat(*([s] * int(c))) if c > 1 else (s if c == 1 else Empty(SEQ))))
            return V(JV.str(uf('str_repeat', SEQ, F64, SEQ)(s, nm(0))))
        if name in ('padStart', 'padEnd'):
            return V(JV.str(uf('str_' + name, SEQ, F64, SEQ, SEQ)(s, nm(0), S(' ') if isu(1) else sq(1))))
        if name == 'replace' and len(vals) == 2 and tag(a(0)) == 'str' and tag(a(1)) == 'str':
            rep = self.seq_const(JV.s(a(1)))
            if rep is None or '$' in rep: raise Unsupported('replace with symbolic/$ replacement')
            return V(JV.str(Replace(s, JV.s(a(0)), JV.s(a(1)))))
        if name == 'lastIndexOf' and len(vals) == 1: return V(JV.num(uf('lastIndexOf', SEQ, SEQ, F64)(s, sq(0))))
        if name == 'localeCompare' and len(vals) == 1: return V(JV.num(uf('localeCompare', SEQ, SEQ, F64)(s, sq(0))))
        raise Unsupported('string method ' + name)

    # ---------------- statements
    def exl(self, stmts, sts):
        outs = []
        for s in stmts:
            nxt = []
            for st in sts:
                n, o = self.ex(s, st)
                nxt += n; outs += o
            sts = self.merge(nxt) if len(nxt) > 1 else nxt
            if len(sts) > self.maxstates: raise Unsupported('too many live states')
            if not sts: break
        return sts, outs

    def ex(self, s, st):
        k = s[0]
        f = getattr(self, 's_' + k.replace('-', '_').replace('.', '_'), None)
        if f is None: raise Unsupported('stmt ' + k)
        return f(s, st)

    def lift(self, brs):
        """expression branches -> (normal [(v, st)], outs)"""
        norm, outs = [], []
        for b in brs:
            if b.k == 'v': norm.append((b.v, b.st))
            elif b.k == 'throw': outs.append(Out('throw', b.v, b.st))
            else: raise Unsupported('stray short-circuit')
        return norm, outs

    def s_empty(self, s, st): return [st], []
    def s_directive(self, s, st): return [st], []

    def s_expr(self, s, st):
        norm, outs = self.lift(self.ev(s[1], st))
        return [x[1] for x in norm], outs

    def s_multi(self, s, st): return self.exl(s[1], [st])

    def s_block(self, s, st):
        st.scopes.append({})
        n, o = self.exl(s[1], [st])
        for x in n: x.scopes.pop()
        for x in o: x.st.scopes.pop()
        return n, o

    def bind_pat(self, p, v, st):
        k = p[0]
        if k == 'pvar': self.declare(p[1], v, st); return True
        raise Unsupported('pattern ' + k)

    def s_let(self, s, st):
        if s[2] is None:
            self.declare(s[1][1], UNDEF, st) if s[1][0] == 'pvar' else (_ for _ in ()).throw(Unsupported('pattern'))
            return [st], []
        if s[1][0] == 'pobj' and s[1][2] is None and all(k[0] == 'str' and p[0] == 'pvar' for k, p in s[1][1]):
            norm, outs = self.lift(self.ev(s[2], st))
            res = []
            for v, s2 in norm:
                hid = heap_id(v)
                if hid is None or hid not in s2.heap or s2.heap[hid].kind != 'obj': raise Unsupported('object destructuring of a non-object')
                for k, p in s[1][1]:
                    s2.scopes[-1][p[1]] = s2.heap[hid].props.get(k[1], UNDEF)
                res.append(s2)
            return res, outs
        if s[1][0] != 'pvar': raise Unsupported('destructuring')
        norm, outs = self.lift(self.ev(s[2], st))
        res = []
        for v, s2 in norm:
            self.declare(s[1][1], v, s2); res.append(s2)
        return res, outs

    s_const = s_let

    def s_var(self, s, st):
        if s[2] is None: return [st], []
        if s[1][0] != 'pvar': raise Unsupported('destructuring')
        norm, outs = self.lift(self.ev(s[2], st))
        res = []
        for v, s2 in norm:
            self.setvar(s[1][1], v, s2); res.append(s2)
        return res, outs

    def s_return(self, s, st):
        if s[1] is None: return [], [Out('ret', UNDEF, st)]
        norm, outs = self.lift(self.ev(s[1], st))
        return [], outs + [Out('ret', v, s2) for v, s2 in norm]

    def s_throw(self, s, st):
        norm, outs = self.lift(self.ev(s[1], st))
        return [], outs + [Out('throw', v, s2) for v, s2 in norm]

    def s_if(self, s, st):
        norm, outs = self.lift(self.ev(s[1], st))
        res = []
        for c, s2 in norm:
            for t, s3 in self.split(truthy(c), s2):
                if t: n, o = self.ex(s[2], s3)
                elif len(s) > 3 and s[3] is not None: n, o = self.ex(s[3], s3)
                else: n, o = [s3], []
                res += n; outs += o
        return (self.merge(res) if len(res) > 1 else res), outs

    def s_break(self, s, st): return [], [Out('break', s[1], st)]
    def s_continue(self, s, st): return [], [Out('continue', s[1], st)]

    def s_label(self, s, st):
        body = s[2]
        if body[0] in ('while', 'for', 'dowhile', 'forof', 'forin'):
            n, o = self.loop(body, st, {s[1]})
        else:
            n, o = self.ex(body, st)
        n2, o2 = list(n), []
        for x in o:
            if x.k == 'break' and x.v == s[1]: n2.append(x.st)
            else: o2.append(x)
        return self.merge(n2), o2

    def s_while(self, s, st): return self.loop(s, st, set())
    def s_dowhile(self, s, st): return self.loop(s, st, set())
    def s_for(self, s, st): return self.loop(s, st, set())

    def s_forof(self, s, st): raise Unsupported('for-of')
    def s_forin(self, s, st): raise Unsupported('for-in')

    def loop(self, s, st, labels):
        k = s[0]
        st.scopes.append({})
        norm_exit, outs, active = [], [], [st]
        if k == 'for':
            init = s[1]
            if init is not None:
                n, o = self.ex(init, st); outs += o; active = n
            cond, update, body = s[2], s[3], s[4]
        elif k == 'while': cond, update, body = s[1], None, s[2]
        else: cond, update, body = s[2], None, s[1]
        first = (k == 'dowhile')
        limit = self.bound; it = -1
        while True:
            it += 1
            if it > limit: break
            if not active: break
            nxt_body = []; concrete = True
            for a in active:
                if first and it == 0: nxt_body.append(a); continue
                if cond is None: nxt_body.append(a); continue
                norm, o = self.lift(self.ev(cond, a)); outs += o
                for c, s2 in norm:
                    tc = simplify(truthy(c))
                    if not (is_true(tc) or is_false(tc)): concrete = False
                    for t, s3 in self.split(tc, s2):
                        (nxt_body if t else norm_exit).append(s3)
            if it == limit and concrete and nxt_body and limit < 4000 and not (first and it == 0):
                limit += max(self.bound, 8)      # the loop condition is decided without a solver (constant trip count): keep unrolling (finite, exact)
            if it == limit:
                for a in nxt_body: self.cut(a, 'loop-bound')
                break
            nxt = []
            for a in nxt_body:
                n, o = self.ex(body, a)
                cont = list(n)
                for x in o:
                    if x.k == 'break' and (x.v is None or x.v in labels): norm_exit.append(x.st)
                    elif x.k == 'continue' and (x.v is None or x.v in labels): cont.append(x.st)
                    else: outs.append(x)
                for c in cont:
                    if update is not None:
                        nn, o2 = self.lift(self.ev(update, c)); outs += o2
                        nxt += [x[1] for x in nn]
                    else: nxt.append(c)
            active = self.merge(nxt) if len(nxt) > 1 else nxt
            if len(active) > self.maxstates: raise Unsupported('too many live states in loop')
        for x in norm_exit: x.scopes.pop()
        for x in outs: x.st.scopes.pop() if len(x.st.scopes) > 1 and False else None
        # scope bookkeeping: loop scope was pushed on the entry state; states derived from it carry it
        ex2 = []
        for x in norm_exit: ex2.append(x)
        for x in outs:
            if x.k in ('ret', 'throw', 'break', 'continue'): x.st.scopes.pop()
        return self.merge(ex2) if len(ex2) > 1 else ex2, outs

    def s_switch(self, s, st):
        norm, outs = self.lift(self.ev(s[1], st))
        res = []
        cases = s[2]
        for d, s2 in norm:
            s2.scopes.append({})
            local, exits, entries = [], [], []
            remaining = [s2]
            for i, (te, body) in enumerate(cases):
                if te is None: continue
                nrem = []
                for r in remaining:
                    n2, o2 = self.lift(self.ev(te, r)); local += o2
                    for tv, r2 in n2:
                        for t, r3 in self.split(jv_seq(d, tv), r2):
                            (entries.append((i, r3)) if t else nrem.append(r3))
                remaining = nrem
            di = next((i for i, c in enumerate(cases) if c[0] is None), None)
            for r in remaining:
                if di is not None: entries.append((di, r))
                else: exits.append(r)
            for i, r in entries:
                cur = [r]
                for j in range(i, len(cases)):
                    n3, o3 = self.exl(cases[j][1], cur)
                    cur = n3
                    for x in o3:
                        if x.k == 'break' and x.v is None: exits.append(x.st)
                        else: local.append(x)
                    if not cur: break
                exits += cur
            for x in exits: x.scopes.pop()
            for x in local: x.st.scopes.pop()
            res += exits; outs += local
        return (self.merge(res) if len(res) > 1 else res), outs

    def s_try(self, s, st):
        body, cpat, cbody, fbody = s[1], s[2], s[3], (s[4] if len(s) > 4 else None)
        st.scopes.append({})
        n, o = self.exl(body, [st])
        for x in n: x.scopes.pop()
        for x in o: x.st.scopes.pop()
        res, outs = list(n), []
        for x in o:
            if x.k == 'throw' and cbody is not None:
                if cpat is not None and cpat[0] != 'pvar': raise Unsupported('catch pattern')
                x.st.scopes.append({})
                if cpat is not None: x.st.scopes[-1][cpat[1]] = x.v
                n2, o2 = self.exl(cbody, [x.st])
                for y in n2: y.scopes.pop()
                for y in o2: y.st.scopes.pop()
                res += n2; outs += o2
            else: outs.append(x)
        if fbody is not None:
            fres, fouts = [], []
            for stt in res:
                n3, o3 = self.exl(fbody, [stt]); fres += n3; fouts += o3
            for x in outs:
                n3, o3 = self.exl(fbody, [x.st])
                fouts += o3
                for y in n3: fouts.append(Out(x.k, x.v, y))
            return self.merge(fres) if len(fres) > 1 else fres, fouts
        return self.merge(res) if len(res) > 1 else res, outs

    def s_fndecl(self, s, st): raise Unsupported('local function declaration')


def pat_names(p):
    if p[0] == 'pvar': return [p[1]]
    return []


def e_dummy(): pass


def onTrue_run(eng, f, s): return f()


# ---------------- running a whole function
def new_state(): return St([], [{}], {}, LOCAL0)


def snapshot(v, st, depth=0):
    if depth > 4: raise Unsupported('deep result')
    hid = heap_id(v)
    if hid is not None and hid in st.heap:
        h = st.heap[hid]
        if h.kind == 'arr': return ('arr', [snapshot(x, st, depth + 1) for x in h.items])
        if h.kind == 'obj': return ('obj', [(k, snapshot(x, st, depth + 1)) for k, x in h.props.items()])
        if h.kind == 'err': return ('err', h.cls, None if 'message' not in h.props else snapshot(h.props['message'], st, depth + 1))
        if h.kind == 'date': return ('date', h.props['ms'])
    if hid is not None and LOCAL0 <= hid < OPAQ0: raise Unsupported('dangling heap value')
    return ('prim', v)


def snap_eq(a, b):
    if a[0] != b[0]: return BoolVal(False)
    if a[0] == 'prim':
        x, y = a[1], b[1]
        if simplify(x).eq(simplify(y)): return BoolVal(True)      # the same term on both sides (Object.is is reflexive, also for NaN)
        tx, ty = tag(x), tag(y)
        if tx is not None and ty is not None:
            if tx != ty: return BoolVal(False)
            if tx == 'num': return nsame(JV.n(x), JV.n(y))
            return jv_seq(x, y)
        return Or(And(JV.is_num(x), JV.is_num(y), nsame(JV.n(x), JV.n(y))), And(Not(JV.is_num(x)), jv_seq(x, y)))
    if a[0] == 'arr':
        if len(a[1]) != len(b[1]): return BoolVal(False)
        return And(*[snap_eq(x, y) for x, y in zip(a[1], b[1])]) if a[1] else BoolVal(True)
    if a[0] == 'date':
        if simplify(a[1]).eq(simplify(b[1])): return BoolVal(True)
        return nsame(JV.n(a[1]), JV.n(b[1]))
    if a[0] == 'obj':
        # record equality: same field names (JS camelCase key == Rust snake_case field), order ignored (a Rust struct has no key order)
        pa = sorted((field_snake(k), v) for k, v in a[1]); pb = sorted((field_snake(k), v) for k, v in b[1])
        if [k for k, _ in pa] != [k for k, _ in pb]: return BoolVal(False)
        return And(*[snap_eq(x[1], y[1]) for x, y in zip(pa, pb)]) if pa else BoolVal(True)
    if a[0] == 'err':
        if a[1] != b[1]: return BoolVal(False)
        if a[2] is None or b[2] is None: return BoolVal(a[2] is None and b[2] is None) if True else None
        return snap_eq(a[2], b[2])


def run_function(prog, fn, params, bound=6, errmsg=True, lang='js', build=None):
    """params: list of JV expressions for the parameters (or build(st) -> params, allocating heap objects). Returns dict(paths=[(pc, kind, snap)], cuts, notes)"""
    eng = Engine(prog, bound=bound)
    st = new_state()
    if build is not None: params = build(st)
    brs = eng.call_fn(fn, params, st, 'top')
    paths = []
    for b in brs:
        if b.k == 'throw':
            sn = snapshot(b.v, b.st)
            paths.append((b.st.pc, 'throw', sn))
        elif b.k == 'v':
            paths.append((b.st.pc, 'ret', snapshot(b.v, b.st)))
        else: raise Unsupported('short-circuit leak')
    return {'paths': paths, 'cuts': eng.cuts, 'steps': eng.steps}
