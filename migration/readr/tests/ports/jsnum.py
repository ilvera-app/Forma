"""jsnum: small helpers a Python port needs to give exactly the JavaScript answers (written by hand for the test ports).
Not part of readr; a builder that only knows the wish file would need the same knowledge."""
import math
import re
from decimal import Decimal, ROUND_HALF_UP

INF = math.inf
JS_WS = '\t\n\v\f\r                  　﻿'


def js_trim(s):
    return s.strip(JS_WS)


def is_integer(x):
    return isinstance(x, float) and math.isfinite(x) and math.floor(x) == x


def js_floor(x):
    if not math.isfinite(x) or x == 0:
        return x
    return float(math.floor(x))


def js_ceil(x):
    if not math.isfinite(x) or x == 0:
        return x
    if -1 < x < 0:
        return -0.0
    return float(math.ceil(x))


def js_trunc(x):
    if not math.isfinite(x) or x == 0:
        return x
    if -1 < x < 0:
        return -0.0
    return float(math.trunc(x))


def js_round(x):
    if not math.isfinite(x) or x == 0:
        return x
    if 0 < x < 0.5:
        return 0.0
    if -0.5 <= x < 0:
        return -0.0
    f = math.floor(x)
    return float(f + 1) if x - f >= 0.5 else float(f)


def js_mod(a, b):
    if b == 0 or a != a or b != b or math.isinf(a):
        return math.nan
    if math.isinf(b):
        return a
    return math.fmod(a, b)


def js_div(a, b):
    if b == 0:
        if a == 0 or a != a:
            return math.nan
        return math.copysign(1.0, a) * math.copysign(1.0, b) * INF
    return a / b


def js_max(*xs):
    r = -INF
    for x in xs:
        if x != x:
            return math.nan
        if x > r or (x == 0 and r == 0 and math.copysign(1, r) < 0):
            r = x
    return r


def js_min(*xs):
    r = INF
    for x in xs:
        if x != x:
            return math.nan
        if x < r or (x == 0 and r == 0 and math.copysign(1, x) < 0):
            r = x
    return r


def js_pow(a, b):
    if b != b:
        return math.nan
    if b == 0:
        return 1.0
    if a != a:
        return math.nan
    if math.isinf(b):
        if abs(a) == 1:
            return math.nan
        if (abs(a) > 1) == (b > 0):
            return INF
        return 0.0
    if a == 0:
        odd = is_integer(b) and math.fmod(b, 2) != 0
        neg = math.copysign(1, a) < 0
        if b > 0:
            return -0.0 if (neg and odd) else 0.0
        return -INF if (neg and odd) else INF
    if a < 0 and not is_integer(b):
        return math.nan
    try:
        return math.pow(a, b)
    except OverflowError:
        odd = is_integer(b) and math.fmod(b, 2) != 0
        return -INF if (a < 0 and odd) else INF


def to_int32(x):
    if not math.isfinite(x):
        return 0
    n = int(x) & 0xffffffff
    return n - (1 << 32) if n >= (1 << 31) else n


def to_uint32(x):
    if not math.isfinite(x):
        return 0
    return int(x) & 0xffffffff


def js_str(x):
    """Number::toString(10)."""
    if x != x:
        return 'NaN'
    if x == 0:
        return '0'
    if x == INF:
        return 'Infinity'
    if x == -INF:
        return '-Infinity'
    if x < 0:
        return '-' + js_str(-x)
    r = repr(x)
    m, _, e = r.partition('e')
    exp = int(e) if e else 0
    ip, _, fp = m.partition('.')
    digits = (ip + fp).lstrip('0')
    power = exp - len(fp)
    while digits.endswith('0'):
        digits = digits[:-1]
        power += 1
    k = len(digits)
    n = power + k
    if k <= n <= 21:
        return digits + '0' * (n - k)
    if 0 < n <= 21:
        return digits[:n] + '.' + digits[n:]
    if -6 < n <= 0:
        return '0.' + '0' * (-n) + digits
    e = n - 1
    es = ('+' if e >= 0 else '-') + str(abs(e))
    return (digits if k == 1 else digits[0] + '.' + digits[1:]) + 'e' + es


def js_to_fixed(x, f):
    if x != x:
        return 'NaN'
    if abs(x) >= 1e21:
        return js_str(x)
    sign = ''
    if x < 0:
        sign = '-'
        x = -x
    q = Decimal(x).quantize(Decimal(1).scaleb(-f), rounding=ROUND_HALF_UP)
    return sign + format(q, 'f')


_DEC = re.compile(r'^[+-]?(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?$')


def js_to_number(s):
    t = js_trim(s)
    if t == '':
        return 0.0
    if t in ('Infinity', '+Infinity'):
        return INF
    if t == '-Infinity':
        return -INF
    for pre, base, pat in (('0x', 16, '[0-9a-fA-F]+'), ('0o', 8, '[0-7]+'), ('0b', 2, '[01]+')):
        if t[:2].lower() == pre:
            return float(int(t[2:], base)) if re.fullmatch(pat, t[2:]) else math.nan
    if _DEC.match(t):
        return float(t)
    return math.nan


def to_int_or_inf(x):
    """ToIntegerOrInfinity."""
    if x != x:
        return 0
    if math.isinf(x):
        return x
    return int(x)


def js_slice(seq, start, end=None):
    """Array/String.prototype.slice index rules on a Python list (e.g. of UTF-16 units)."""
    n = len(seq)

    def rel(x):
        x = to_int_or_inf(x)
        if x < 0:
            return max(n + x, 0)
        return min(x, n)
    a = rel(start)
    b = n if end is None else rel(end)
    return seq[int(a):int(b)] if a < b else seq[0:0]
