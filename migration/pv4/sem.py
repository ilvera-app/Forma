"""JS value model for the symbolic executor (z3). Exact IEEE doubles, UTF-16 strings as Seq(BitVec16).
Hard primitives (string->number, number->string, regex, trig, ...) are UNINTERPRETED functions: the same on both
sides of an equivalence, so a PROOF through them is sound; a difference found through them is only a candidate
and is always re-run in node before it counts."""
import struct
from z3 import *

F64 = Float64()
BV16 = BitVecSort(16)
SEQ = SeqSort(BV16)
RNE_, RTZ_, RTP_, RTN_ = RNE(), RTZ(), RTP(), RTN()

_JV = Datatype('JV')
_JV.declare('undef'); _JV.declare('null')
_JV.declare('bool', ('b', BoolSort()))
_JV.declare('num', ('n', F64))
_JV.declare('str', ('s', SEQ))
_JV.declare('obj', ('o', IntSort()))
JV = _JV.create()


class Unsupported(Exception):
    pass


def fpbits(bits):
    return fpBVToFP(BitVecVal(bits, 64), F64)


NAN = fpNaN(F64); PINF = fpPlusInfinity(F64); NINF = fpMinusInfinity(F64); NZERO = fpMinusZero(F64); ZERO = fpPlusZero(F64)


def dbl(x):
    if isinstance(x, str):
        return {'NaN': NAN, '-0': NZERO, 'Infinity': PINF, '-Infinity': NINF}[x]
    return fpbits(struct.unpack('<Q', struct.pack('<d', float(x)))[0])


ONE = dbl(1.0); NONE = dbl(-1.0)


def seq_lit(units):
    if not units:
        return Empty(SEQ)
    parts = [Unit(BitVecVal(u, 16)) for u in units]
    return parts[0] if len(parts) == 1 else Concat(*parts)


def str_units(s):
    b = s.encode('utf-16-le', 'surrogatepass')
    return [b[i] | (b[i + 1] << 8) for i in range(0, len(b), 2)]


def sv(s):
    return JV.str(seq_lit(str_units(s)))


def nv(x):
    return JV.num(x if isinstance(x, ExprRef) else dbl(x))


UNDEF = JV.undef
NULL = JV.null


def bv(b):
    return JV.bool(BoolVal(b) if isinstance(b, bool) else b)


def tag(v):
    """static constructor name of a JV expression if known, else None"""
    s = simplify(v)
    if is_app(s) and s.decl().kind() == Z3_OP_DT_CONSTRUCTOR:
        return s.decl().name()
    return None


def ITE(c, a, b):
    c = simplify(c)
    if is_true(c):
        return a
    if is_false(c):
        return b
    return If(c, a, b)


_UF = {}


def uf(name, *sorts):
    k = (name,) + tuple(str(s) for s in sorts)
    if k not in _UF:
        _UF[k] = Function('uf_%s_%d' % (name, len(_UF)), *sorts)
    return _UF[k]


def S(x):
    return seq_lit(str_units(x))


def const_str(x):
    """python str of a concrete Seq expression, else None"""
    x = simplify(x); units = []

    def rec(y):
        if is_app(y) and y.decl().kind() == Z3_OP_SEQ_EMPTY: return True
        if is_app(y) and y.decl().kind() == Z3_OP_SEQ_UNIT:
            a = simplify(y.arg(0))
            if is_bv_value(a): units.append(a.as_long()); return True
            return False
        if is_app(y) and y.decl().kind() == Z3_OP_SEQ_CONCAT: return all(rec(c) for c in y.children())
        return False
    if not rec(x): return None
    return bytes(b for u in units for b in (u & 255, u >> 8)).decode('utf-16-le', 'surrogatepass')


from jsnum import _WS


def js_str_to_num(s):
    import re
    t = s.strip(_WS)
    if t == '': return 0.0
    if t in ('Infinity', '+Infinity'): return float('inf')
    if t == '-Infinity': return float('-inf')
    if re.fullmatch(r'0[xX][0-9a-fA-F]+', t): return float(int(t, 16))
    if re.fullmatch(r'0[oO][0-7]+', t): return float(int(t[2:], 8))
    if re.fullmatch(r'0[bB][01]+', t): return float(int(t[2:], 2))
    if re.fullmatch(r'[+-]?(\d+\.?\d*([eE][+-]?\d+)?|\.\d+([eE][+-]?\d+)?)', t): return float(t)
    return float('nan')


def js_num_to_str(x):
    import math
    if x != x: return 'NaN'
    if x == 0: return '0'
    if math.isinf(x): return 'Infinity' if x > 0 else '-Infinity'
    sign = '-' if x < 0 else ''; x = abs(x)
    r = repr(x); m = 'e' in r
    mant, ex = (r.split('e') + ['0'])[:2] if m else (r, '0')
    if '.' in mant: ip, fp = mant.split('.')
    else: ip, fp = mant, ''
    digits = (ip + fp).lstrip('0'); lead = len(ip + fp) - len((ip + fp).lstrip('0'))
    n = len(ip) - lead + int(ex)
    digits = digits.rstrip('0') or '0'; k = len(digits)
    if k <= n <= 21: return sign + digits + '0' * (n - k)
    if 0 < n <= 21: return sign + digits[:n] + '.' + digits[n:]
    if -6 < n <= 0: return sign + '0.' + '0' * (-n) + digits
    e = n - 1; es = ('+' if e >= 0 else '-') + str(abs(e))
    return sign + (digits[0] + ('.' + digits[1:] if k > 1 else '')) + 'e' + es


def _fp_py(n):
    import struct
    n = simplify(n)
    if not is_fp_value(n): return None
    if n.isNaN(): return float('nan')
    return struct.unpack('<d', struct.pack('<Q', simplify(fpToIEEEBV(n)).as_long()))[0]


# ---- conversions
def to_prim(v):
    t = tag(v)
    if t is not None and t != 'obj':
        return v
    r = uf('o2p', IntSort(), JV)(JV.o(v))
    r = If(JV.is_obj(r), JV.undef, r)
    if t == 'obj':
        return r
    return If(JV.is_obj(v), r, v)


def to_num(v):
    t = tag(v)
    if t == 'num': return simplify(JV.n(v))
    if t == 'undef': return NAN
    if t == 'null': return ZERO
    if t == 'bool': return ITE(JV.b(v), ONE, ZERO)
    if t == 'str':
        c = const_str(JV.s(v))
        if c is not None: return dbl(js_str_to_num(c))
        return uf('s2n', SEQ, F64)(JV.s(v))
    if t == 'obj': return to_num(to_prim(v))
    s_ = simplify(v)
    if is_app(s_) and s_.decl().kind() == Z3_OP_ITE:      # distribute over if-then-else (table lookups: If(in range, num(c), undef))
        return If(s_.arg(0), to_num(s_.arg(1)), to_num(s_.arg(2)))
    p = to_prim(v)
    return If(JV.is_num(p), JV.n(p), If(JV.is_undef(p), NAN, If(JV.is_null(p), ZERO,
              If(JV.is_bool(p), If(JV.b(p), ONE, ZERO), uf('s2n', SEQ, F64)(JV.s(p))))))


def num_to_str(x):
    x = simplify(x)
    py = _fp_py(x)
    if py is not None: return S(js_num_to_str(py))
    return If(fpIsNaN(x), S('NaN'), If(fpIsZero(x), S('0'),
              If(fpIsInf(x), If(fpIsNegative(x), S('-Infinity'), S('Infinity')), uf('n2s', F64, SEQ)(x))))


def to_str(v):
    t = tag(v)
    if t == 'str': return simplify(JV.s(v))
    if t == 'undef': return S('undefined')
    if t == 'null': return S('null')
    if t == 'bool': return ITE(JV.b(v), S('true'), S('false'))
    if t == 'num': return num_to_str(JV.n(v))
    if t == 'obj': return to_str(to_prim(v))
    p = to_prim(v)
    return If(JV.is_str(p), JV.s(p), If(JV.is_num(p), num_to_str(JV.n(p)), If(JV.is_undef(p), S('undefined'),
              If(JV.is_null(p), S('null'), If(JV.b(p), S('true'), S('false'))))))


def truthy(v):
    t = tag(v)
    if t in ('undef', 'null'): return BoolVal(False)
    if t == 'bool': return simplify(JV.b(v))
    if t == 'num': n = JV.n(v); return simplify(Not(Or(fpIsZero(n), fpIsNaN(n))))
    if t == 'str': return simplify(Length(JV.s(v)) > 0)
    if t == 'obj': return BoolVal(True)
    return Or(JV.is_obj(v), And(JV.is_bool(v), JV.b(v)), And(JV.is_num(v), Not(fpIsZero(JV.n(v))), Not(fpIsNaN(JV.n(v)))),
              And(JV.is_str(v), Length(JV.s(v)) > 0))


def typeof(v):
    t = tag(v)
    m = {'undef': 'undefined', 'null': 'object', 'bool': 'boolean', 'num': 'number', 'str': 'string'}
    if t in m: return JV.str(S(m[t]))
    isfn = uf('isfn', IntSort(), BoolSort())
    if t == 'obj': return If(isfn(JV.o(v)), JV.str(S('function')), JV.str(S('object')))
    return If(JV.is_undef(v), JV.str(S('undefined')), If(JV.is_null(v), JV.str(S('object')), If(JV.is_bool(v), JV.str(S('boolean')),
              If(JV.is_num(v), JV.str(S('number')), If(JV.is_str(v), JV.str(S('string')),
              If(isfn(JV.o(v)), JV.str(S('function')), JV.str(S('object'))))))))


# ---- numbers
def nsame(a, b):  # Object.is on numbers
    return Or(And(fpIsNaN(a), fpIsNaN(b)), And(fpEQ(a, b), Or(Not(fpIsZero(a)), fpIsNegative(a) == fpIsNegative(b))))


def fmod(x, y):
    r = fpRem(x, y)
    sx = fpIsNegative(x)
    fix = And(Not(fpIsZero(r)), Not(fpIsNaN(r)), fpIsNegative(r) != sx)
    ay = fpAbs(y)
    adj = fpAdd(RNE_, r, If(sx, fpNeg(ay), ay))
    res = If(fix, adj, r)
    return If(Or(fpIsNaN(x), fpIsNaN(y), fpIsInf(x), fpIsZero(y)), NAN,
              If(fpIsInf(y), x, If(fpIsZero(r), If(sx, NZERO, ZERO), res)))


def ite_map(f, x, depth=0):
    """push a function into an if-then-else tree whose leaves are constants (lookup tables): f is then evaluated on constants only"""
    if depth < 14 and is_app(x) and x.decl().kind() == Z3_OP_ITE:
        return If(x.arg(0), ite_map(f, x.arg(1), depth + 1), ite_map(f, x.arg(2), depth + 1))
    if is_fp_value(x): return simplify(f(x))
    return f(x)


def to_int32(x):
    x = simplify(x)
    if is_app(x) and x.decl().kind() == Z3_OP_ITE: return ite_map(_to_int32, x)
    return _to_int32(x)


def _to_int32(x):  # JS ToInt32 -> BitVec 32 (exact)
    a = fpAbs(fpRoundToIntegral(RTZ_, x))
    big = fpGEQ(a, dbl(2.0 ** 84))
    u = fpToUBV(RTZ_, a, BitVecSort(128))
    low = Extract(31, 0, u)
    res = If(fpIsNegative(x), -low, low)
    return If(Or(fpIsNaN(x), fpIsInf(x), big), BitVecVal(0, 32), res)


def sbv32_to_f(b): return fpToFP(RNE_, b, F64)
def ubv32_to_f(b): return fpToFPUnsigned(RNE_, b, F64)
def fpint(x): return BV2Int(fpToSBV(RTZ_, x, BitVecSort(64)), True)
def int_to_f(i): return fpToFP(RNE_, Int2BV(i, 64), F64)


def js_round(x):
    """JS Math.round = floor(x + 1/2) in exact arithmetic, -0 kept, |x| >= 2^52 unchanged.  FP form (x - floor(x) is exact): tested against node on 2e6 inputs (jsround_test.mjs), see PASS_LINES"""
    f = fpRoundToIntegral(RTN_, x)
    r = If(fpGEQ(fpSub(RNE_, x, f), dbl(0.5)), fpAdd(RNE_, f, ONE), f)
    r2 = If(And(fpEQ(r, ZERO), fpLT(x, ZERO)), NZERO, r)
    return If(Or(fpIsNaN(x), fpIsInf(x), fpEQ(x, ZERO)), x, If(fpGEQ(fpAbs(x), dbl(4503599627370496.0)), x, r2))


def js_min(a, b):
    return If(Or(fpIsNaN(a), fpIsNaN(b)), NAN, If(And(fpIsZero(a), fpIsZero(b)), If(fpIsNegative(a), a, b), If(fpLT(a, b), a, b)))


def js_max(a, b):
    return If(Or(fpIsNaN(a), fpIsNaN(b)), NAN, If(And(fpIsZero(a), fpIsZero(b)), If(fpIsNegative(a), b, a), If(fpGT(a, b), a, b)))


def js_sign(x): return If(Or(fpIsNaN(x), fpIsZero(x)), x, If(fpGT(x, ZERO), ONE, NONE))
def to_int_or_inf(x): return If(fpIsNaN(x), ZERO, If(fpIsInf(x), x, fpAdd(RNE_, fpRoundToIntegral(RTZ_, x), ZERO)))
def is_int(x): return And(Not(fpIsNaN(x)), Not(fpIsInf(x)), fpEQ(fpRoundToIntegral(RTZ_, x), x))


BV64 = BitVecSort(64)


def fin_bv(x):
    """x = ToIntegerOrInfinity(num) -> (huge_or_inf, signed BV64 value (0 when huge), negative).  |x| >= 2^53 is treated as 'huge' (strings are shorter than 2^32)"""
    t = to_int_or_inf(x)
    big = Or(fpIsInf(t), fpGEQ(fpAbs(t), dbl(2.0 ** 53)))
    return big, fpToSBV(RTZ_, If(big, ZERO, t), BV64), fpIsNegative(t)


def fin_int(x):
    big, fb, neg = fin_bv(x)
    return big, BV2Int(fb, True), neg


def nbv(n): return Int2BV(n, 64)      # string length (< 2^32 by assumption) as BV64


def clamp_bv(x, nb):
    inf, fin, neg = fin_bv(x)
    return If(inf, If(neg, BitVecVal(0, 64), nb), If(fin < 0, BitVecVal(0, 64), If(fin > nb, nb, fin)))


def rel_bv(x, nb):
    inf, fin, neg = fin_bv(x)
    return If(inf, If(neg, BitVecVal(0, 64), nb), If(fin < 0, If(nb + fin < 0, BitVecVal(0, 64), nb + fin), If(fin > nb, nb, fin)))


# ---- operators on JV
def jv_add(a, b):
    ta, tb = tag(a), tag(b)
    if ta == 'num' and tb == 'num':
        return JV.num(fpAdd(RNE_, JV.n(a), JV.n(b)))
    pa, pb = to_prim(a), to_prim(b)
    tpa, tpb = tag(pa), tag(pb)
    if tpa == 'str' or tpb == 'str':
        return JV.str(Concat(to_str(pa), to_str(pb)))
    if tpa is not None and tpb is not None:
        return JV.num(fpAdd(RNE_, to_num(pa), to_num(pb)))
    return If(Or(JV.is_str(pa), JV.is_str(pb)), JV.str(Concat(to_str(pa), to_str(pb))), JV.num(fpAdd(RNE_, to_num(pa), to_num(pb))))


def slt(a, b): return uf('slt', SEQ, SEQ, BoolSort())(a, b)   # code-unit lexicographic order (uninterpreted)


def jv_lt(a, b, orequal=False):
    pa, pb = to_prim(a), to_prim(b)
    tpa, tpb = tag(pa), tag(pb)

    def numcmp():
        x, y = to_num(pa), to_num(pb)
        return fpLEQ(x, y) if orequal else fpLT(x, y)

    def strcmp():
        x, y = to_str(pa), to_str(pb)
        return Not(slt(y, x)) if orequal else slt(x, y)
    if tpa == 'str' and tpb == 'str': return strcmp()
    if tpa is not None and tpb is not None: return numcmp()
    return If(And(JV.is_str(pa), JV.is_str(pb)), strcmp(), numcmp())


def jv_cmp(op, a, b):
    """lt le gt ge. gt(a,b) = lt(b,a) (operand order only matters for coercion side effects, not modelled)"""
    if op == 'lt': return jv_lt(a, b)
    if op == 'le': return jv_lt(a, b, True)
    if op == 'gt': return jv_lt(b, a)
    if op == 'ge': return jv_lt(b, a, True)
    raise Unsupported('cmp ' + op)


def jv_seq(a, b):
    ta, tb = tag(a), tag(b)
    if ta is not None and tb is not None:
        if ta != tb: return BoolVal(False)
        if ta in ('undef', 'null'): return BoolVal(True)
        if ta == 'bool': return JV.b(a) == JV.b(b)
        if ta == 'num': return fpEQ(JV.n(a), JV.n(b))
        if ta == 'str': return JV.s(a) == JV.s(b)
        return JV.o(a) == JV.o(b)
    return Or(And(JV.is_undef(a), JV.is_undef(b)), And(JV.is_null(a), JV.is_null(b)),
              And(JV.is_bool(a), JV.is_bool(b), JV.b(a) == JV.b(b)),
              And(JV.is_num(a), JV.is_num(b), fpEQ(JV.n(a), JV.n(b))),
              And(JV.is_str(a), JV.is_str(b), JV.s(a) == JV.s(b)),
              And(JV.is_obj(a), JV.is_obj(b), JV.o(a) == JV.o(b)))


def jv_leq(a, b):  # ==
    ta, tb = tag(a), tag(b)
    nul = lambda v: Or(JV.is_undef(v), JV.is_null(v))
    if ta is not None and tb is not None:
        if ta in ('undef', 'null') or tb in ('undef', 'null'):
            return BoolVal(ta in ('undef', 'null') and tb in ('undef', 'null'))
        if ta == tb: return jv_seq(a, b)
        if ta == 'obj' or tb == 'obj':
            o, p = (a, b) if ta == 'obj' else (b, a)
            return jv_leq(to_prim(o), p)
    anul, bnul = nul(a), nul(b)
    pa, pb = to_prim(a), to_prim(b)
    rest = If(And(JV.is_str(pa), JV.is_str(pb)), JV.s(pa) == JV.s(pb), fpEQ(to_num(pa), to_num(pb)))
    return If(Or(anul, bnul), And(anul, bnul), If(And(JV.is_obj(a), JV.is_obj(b)), JV.o(a) == JV.o(b), rest))


# ---- strings (receiver is a Seq); index maths in Int, exactly as the spec
def rel_idx_i(x, n): return BV2Int(rel_bv(x, nbv(n)), True)


def clamp_idx_i(x, n): return BV2Int(clamp_bv(x, nbv(n)), True)


def s_slice(s, a, b, bundef=None):
    n = Length(s); f = rel_idx_i(a, n); t = n if b is None else (rel_idx_i(b, n) if bundef is None else If(bundef, n, rel_idx_i(b, n)))
    return If(f >= t, Empty(SEQ), SubSeq(s, f, t - f))


def s_substring(s, a, b, bundef=None):
    n = Length(s); x = clamp_idx_i(a, n); y = n if b is None else (clamp_idx_i(b, n) if bundef is None else If(bundef, n, clamp_idx_i(b, n)))
    lo = If(x > y, y, x); hi = If(x > y, x, y)
    return SubSeq(s, lo, hi - lo)


def in_range_bv(i, nb):
    big, fin, neg = fin_bv(i)
    return And(Not(big), fin >= 0, fin < nb), fin


def _in_range(i, n):
    ok, fin = in_range_bv(i, nbv(n))
    return ok, BV2Int(fin, True)


in_range_i = _in_range


def s_code_at(s, i):
    ok, fin = _in_range(i, Length(s))
    return If(ok, ubv32_to_f(ZeroExt(16, s[fin])), NAN)


def s_char_at(s, i):
    ok, fin = _in_range(i, Length(s))
    return If(ok, SubSeq(s, fin, 1), Empty(SEQ))


def s_index_of(s, t, pos=None):
    n = Length(s)
    p = IntVal(0) if pos is None else clamp_idx_i(pos, n)
    return int_to_f(IndexOf(s, t, p))


def timeclip(x):
    """JS TimeClip == rtlib JsDate::new: NaN unless finite and |x| <= 8.64e15, else trunc(x) + 0"""
    return If(Or(fpIsNaN(x), fpIsInf(x), fpGT(fpAbs(x), dbl(8.64e15))), NAN, fpAdd(RNE_, fpRoundToIntegral(RTZ_, x), ZERO))
