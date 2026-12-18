"""PR5 prover models (installed by e2e/pv_t4helpers.py). Each item is listed in pr5/TRUST_ADD.md.
A1 (JS side): String.fromCharCode.apply(null|undefined, ARR) where ARR is an array whose items are all known (a literal array in
    the heap) = String.fromCharCode(item0, item1, ...) (ES2023 22.1.2.1 + 20.2.3.1: apply calls the function with the list items as
    arguments). Anything else stays Unsupported (honest UNKNOWN)."""


def _is_fromcharcode(recv):
    if not (isinstance(recv, list) and len(recv) >= 3 and recv[0] == 'get' and recv[1][:2] == ['var', 'String']): return False
    if len(recv) > 3 and recv[3]: return False      # optional chaining
    k = recv[2]
    return (isinstance(k, list) and k[:2] == ['str', 'fromCharCode']) or k == 'fromCharCode'


def install_a1():
    import engine
    from engine import Unsupported
    from engine import heap_id
    E = engine.Engine
    if getattr(E, '_pr5a1', False): return
    old = E.e_mcall

    def e_mcall(self, e, st):
        recv, name, args = e[1], e[2], e[3]
        opt = e[4] if len(e) > 4 else False
        if name == 'apply' and not opt and len(args) == 2 and args[0][0] in ('null', 'undef') and _is_fromcharcode(recv) and self.lookup('String', st) is None:
            def k(arr, s):
                hid = heap_id(arr)
                if hid is None or hid not in s.heap or s.heap[hid].kind != 'arr': raise Unsupported('fromCharCode.apply of a non-array')
                return self.static_call('String', 'fromCharCode', list(s.heap[hid].items), s)
            return self.bind(self.ev(args[1], st), k)
        return old(self, e, st)
    E.e_mcall = e_mcall
    E._pr5a1 = True


def install_a2():
    """A2 (Rust side): rtlib s_from_code(x) = vec![(to_u32(x) & 0xFFFF) as u16] = one code unit, the low 16 bits of ToUint32(x);
    modelled exactly like the JS side's String.fromCharCode(x): Unit(Extract(15, 0, ToInt32(x))) (same low 16 bits)."""
    import rust3
    from sem import JV, to_int32
    from z3 import Unit, Extract
    R = rust3.Rust3Engine
    if getattr(R, '_pr5a2', False): return
    old = R.rhelper

    def rhelper(self, name, vals):
        if name == 's_from_code' and len(vals) == 1 and name not in self.fndefs: return JV.str(Unit(Extract(15, 0, to_int32(JV.n(vals[0])))))
        return old(self, name, vals)
    R.rhelper = rhelper
    R._pr5a2 = True


def _kconst(a):
    """a z3 f64 term that is a numeral with an integer value 0 <= k < 2^31 -> k, else None"""
    from sem import _fp_py
    try: v = _fp_py(a)
    except Exception: return None
    if v is None or v != v or v in (float('inf'), float('-inf')) or v != int(v) or not (0 <= v < 2 ** 31): return None
    return int(v)


def install_a3():
    """A3 (both sides, same text): text index operations with a CONSTANT index k (integer, 0 <= k < 2^31) are written in one
    canonical z3 form, so the two sides give the same term (before: two different but equal encodings, the solver timed out).
      JS s.charAt(k)  = Rust s_char_at(s, k)       = SubSeq(s, k, 1)            (z3: empty when k >= len; JS/Rust: "" when k >= len)
      JS s.slice(k)   = Rust s_slice(s, k, None)   = SubSeq(s, k, Length(s)-k)  (z3: empty when k >= len; JS/Rust: from min(k,len) to len)
    Other arguments use the old models unchanged."""
    import engine, rust3, rust2
    from z3 import SubSeq, Length
    if getattr(engine, '_pr5a3', False): return
    o_ca, o_sl, o_rca, o_rsl = engine.s_char_at, engine.s_slice, rust3.r_s_char_at, rust3.r_s_slice

    def s_char_at(s, i):
        k = _kconst(i)
        return SubSeq(s, k, 1) if k is not None else o_ca(s, i)

    def s_slice(s, a, b, bundef=None):
        k = _kconst(a)
        if k is not None and b is None: return SubSeq(s, k, Length(s) - k)
        return o_sl(s, a, b, bundef)

    def r_s_char_at(s, i):
        k = _kconst(i)
        return SubSeq(s, k, 1) if k is not None else o_rca(s, i)

    def r_s_slice(s, a, b):
        k = _kconst(a)
        if k is not None and b is None: return SubSeq(s, k, Length(s) - k)
        return o_rsl(s, a, b)
    engine.s_char_at, engine.s_slice = s_char_at, s_slice
    rust3.r_s_char_at, rust3.r_s_slice = r_s_char_at, r_s_slice
    rust2.r_s_char_at = r_s_char_at
    engine._pr5a3 = True


HELPER_SHA5 = {'pr5_code_point_at': 'd10e8206bbc85db2c5794f5b7be07128c0813ed2a2e11d1ed3c9a9c9bfa948b5',
               'pr5_to_fixed': 'de05d77fb68346e9ed0177b618ed93e43b4696e91776be741cc3699a299f52ea'}
TOFIXED_MSG = 'toFixed() digits argument must be between 0 and 100'


def _to_fixed(self, x, d, st):
    """A13: Number.prototype.toFixed: f = ToIntegerOrInfinity(d); f infinite, < 0 or > 100 -> RangeError (V8 message); else the unknown
    function toFixed(x, f) (the same one on both sides; the Rust helper pr5_to_fixed is the checked port, sha-locked)."""
    from z3 import If, Or, fpIsNaN, fpIsInf, fpLT, fpGT, fpRoundToIntegral
    from sem import JV, uf, F64, SEQ, ZERO, RTZ_, dbl, S
    from engine import Br
    f = If(fpIsNaN(d), ZERO, fpRoundToIntegral(RTZ_, d))
    bad = Or(fpIsInf(f), fpLT(f, ZERO), fpGT(f, dbl(100.0)))
    out = []
    for b, s2 in self.split(bad, st):
        if b: out.append(self.throw_err(s2, 'RangeError', JV.str(S(TOFIXED_MSG))))
        else: out.append(Br('v', JV.str(uf('toFixed', F64, F64, SEQ)(x, f)), s2))
    return out


def _code_point_at_k(s, k):
    """ES2023 22.1.3.4 String.prototype.codePointAt(k) for a constant integer k >= 0, as a JV value (undefined or number)."""
    from z3 import Length, ZeroExt, ULE, And, If, BitVecVal
    from sem import JV, UNDEF, ubv32_to_f
    L = Length(s)
    first = ZeroExt(16, s[k]); second = ZeroExt(16, s[k + 1])
    lead = And(ULE(BitVecVal(0xD800, 32), first), ULE(first, BitVecVal(0xDBFF, 32)))
    trail = And(ULE(BitVecVal(0xDC00, 32), second), ULE(second, BitVecVal(0xDFFF, 32)))
    pair = (first - 0xD800) * 0x400 + (second - 0xDC00) + 0x10000
    cp = If(And(lead, k + 1 < L, trail), pair, first)
    return If(k < L, JV.num(ubv32_to_f(cp)), UNDEF)


def install_a5():
    """A5: JS s.codePointAt(k) and the printed Rust helper pr5_code_point_at(s, k) (sha-locked text, t4/ty1/tprint.mjs PR3_HELPERS)
    for a CONSTANT integer index 0 <= k < 2^31: both = _code_point_at_k (same formula, exact; checked vs node pr5/tools/rechk/check_b.py).
    Other index arguments: Unsupported (honest UNKNOWN)."""
    import engine, rust3, hashlib
    from engine import Unsupported
    from sem import JV, tag
    E = engine.Engine; R = rust3.Rust3Engine
    if getattr(E, '_pr5a5', False): return
    old_sm = E.str_method

    def str_method(self, s, name, vals, st):
        if name == 'codePointAt' and len(vals) == 1:
            k = _kconst(JV.n(vals[0])) if tag(vals[0]) == 'num' else None
            if k is None: raise Unsupported('codePointAt with a non-constant index')
            return self.V(_code_point_at_k(s, k), st)
        return old_sm(self, s, name, vals, st)
    E.str_method = str_method
    old_me = E.method

    def method(self, r, name, vals, st, opt, argnodes):
        if name == 'toFixed' and not opt and tag(r) == 'num' and len(vals) <= 1:
            from sem import to_num, ZERO
            return _to_fixed(self, JV.n(r), to_num(vals[0]) if vals else ZERO, st)
        return old_me(self, r, name, vals, st, opt, argnodes)
    E.method = method
    old_rc = R.e_rcall

    def e_rcall(self, e, st):
        if e[1] == 'pr5_code_point_at' and len(e[2]) == 2 and e[1] in getattr(rust3, '_PR5_HELPERS_OK', ()):
            def k2(vals, s2):
                k = _kconst(JV.n(vals[1])) if tag(vals[1]) == 'num' else None
                if k is None: raise Unsupported('pr5_code_point_at with a non-constant index')
                return self.V(_code_point_at_k(JV.s(vals[0]), k), s2)
            return self.eval_list(e[2], st, k2)
        if e[1] == 'pr5_to_fixed' and len(e[2]) == 2 and e[1] in getattr(rust3, '_PR5_HELPERS_OK', ()):
            return self.eval_list(e[2], st, lambda vals, s2: _to_fixed(self, JV.n(vals[0]), JV.n(vals[1]), s2))
        return old_rc(self, e, st)
    R.e_rcall = e_rcall
    old_p3 = rust3.parse3
    import pv_pr3

    def parse3(text):   # PR5 helper bodies with the checked text are not parsed (modelled by name above); changed text is parsed as code
        rust3._PR5_HELPERS_OK = set()
        for nm, h in HELPER_SHA5.items():
            t = pv_pr3._fn_text(text, nm)
            if t is not None and hashlib.sha256(t.encode()).hexdigest() == h:
                text = text.replace(t, ''); rust3._PR5_HELPERS_OK.add(nm)
        return old_p3(text)
    rust3.parse3 = parse3
    E._pr5a5 = True


def install_a6():
    """A6 (Rust side, soundness fix + new case): `a == b` / `a != b` where at least one side may be a number (Option<f64> vs f64 or
    Option<f64>): Rust compares Some(x) == Some(y) with IEEE x == y (NaN != NaN, 0.0 == -0.0), None == None, Some != None.
    Before: refused when one side was a known number; structural equality (NaN == NaN, 0.0 != -0.0: WRONG for f64) when both were unknown.
    Now: If(both numbers, IEEE equality, structural equality) - structural is right for undefined/text/bool."""
    import rust3
    from rust3 import RustEngine
    from sem import JV, tag
    from z3 import If, And, Not, fpEQ
    R = rust3.Rust3Engine
    if getattr(R, '_pr5a6', False): return
    old = R.e_rbin

    def e_rbin(self, e, st):
        op = e[1]
        if op not in ('==', '!='): return old(self, e, st)

        def g(a, b, s):
            ta, tb = tag(a), tag(b)
            if ta == 'num' and tb == 'num': return RustEngine.e_rbin(self, ['rbin', op, ['_c', a], ['_c', b]], s)
            if ta in ('bool', 'str') or tb in ('bool', 'str') or ta == 'undef' or tb == 'undef' or ta == 'obj' or tb == 'obj':
                return old(self, ['rbin', op, ['_c', a], ['_c', b]], s)
            eq = If(And(JV.is_num(a), JV.is_num(b)), fpEQ(JV.n(a), JV.n(b)), a == b)
            return self.V(JV.bool(eq if op == '==' else Not(eq)), s)
        return self.bind(self.ev(e[2], st), lambda a, s1: self.bind(self.ev(e[3], s1), lambda b, s2: g(a, b, s2)))
    R.e_rbin = e_rbin
    R._pr5a6 = True


_PR5B_N = [0]


def install_b1():
    """PR5b B1: Rust `if let Some(v) = E { A } [else { B }]` is read as: let t = E; if t is not None { let v = t; A } [else B]
    (Option = undefined | value, as in the B9 `match` model of pv_pr3). Only the plain `Some(name)` pattern; anything else stays unsupported."""
    import rust3
    P = rust3.P3
    if getattr(P, '_pr5b1', False): return
    old_stmt = P.stmt

    def stmt(self, allow_tail=False):
        k, v = self.peek()
        if k == 'id' and v == 'if' and self.peek(1)[1] == 'let' and self.peek(2)[1] == 'Some' and self.peek(3)[1] == '(' and self.peek(5)[1] == ')' and self.peek(6)[1] == '=':
            self.i += 3; self.need('('); name = self.nxt()[1]; self.need(')'); self.need('=')
            x = self.expr(); then = self.block_tail(); els = None
            if self.eat('else'):
                els = self.if_expr() if self.is_('if') else self.block_tail()
            _PR5B_N[0] += 1; tmp = '_pr5b_t%d' % _PR5B_N[0]
            cond = ['rmeth', ['var', tmp], 'is_some', []]
            then2 = ['rblk', [['let', ['pvar', name], ['var', tmp]]] + list(then[1]), then[2]]
            e = ['rif', cond, then2, els]
            out = [['let', ['pvar', tmp], x]]
            if self.is_('}') and allow_tail and False: pass
            self.eat(';'); out.append(['expr', e]); return out
        return old_stmt(self, allow_tail)
    P.stmt = stmt
    P._pr5b1 = True


def install_b3():
    """PR5b B3: Rust `x.is_some_and(truthy_num)` on an Option<f64> (number or undefined, as everywhere in rust3) =
    x is not undefined AND the number is truthy (not 0, not NaN). rtlib: Option::is_some_and + truthy_num (rtlib truthy_num: !(x == 0.0 || x.is_nan()))."""
    import rust3
    from sem import JV, tag
    from z3 import If, Not, Or, BoolVal, fpEQ, fpIsNaN
    from sem import ZERO
    R = rust3.Rust3Engine
    if getattr(R, '_pr5b3', False): return
    old = R.e_rmeth

    def e_rmeth(self, e, st):
        if e[2] == 'is_some_and' and len(e[3]) == 1 and e[3][0][:2] == ['var', 'truthy_num'] and 'truthy_num' not in self.fndefs:
            def f(r, s):
                n = JV.n(r)
                return self.V(JV.bool(If(JV.is_undef(r), BoolVal(False), Not(Or(fpEQ(n, ZERO), fpIsNaN(n))))), s)
            return self.bind(self.ev(e[1], st), f)
        return old(self, e, st)
    R.e_rmeth = e_rmeth
    R._pr5b3 = True


def install():
    install_a1()
    install_a2()
    install_a3()
    install_a5()
    install_a6()
    install_b1()
    install_b3()
