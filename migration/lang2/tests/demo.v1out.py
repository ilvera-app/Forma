import math
def _div(a, b):
    try: return a / b
    except ZeroDivisionError:
        if a != a or a == 0: return math.nan
        return math.copysign(math.inf, a) * math.copysign(1.0, b)
def _mod(a, b):
    if b == 0 or a != a or b != b or math.isinf(a): return math.nan
    if math.isinf(b): return a
    return math.fmod(a, b)
def _odd(x): return x != x or math.isinf(x) or x == 0          # NaN, +-infinity, +-0 come back unchanged from floor/ceil/trunc/round
def _floor(x): return x if _odd(x) else float(math.floor(x))
def _ceil(x):
    if _odd(x): return x
    r = float(math.ceil(x))
    return math.copysign(0.0, -1.0) if r == 0 and x < 0 else r      # JS: Math.ceil(-0.3) is -0
def _trunc(x): return x if _odd(x) else math.copysign(float(math.trunc(x)), x)   # JS: Math.trunc(-0.3) is -0
def _round(x):                                                         # JS: nearest integer, ties toward +infinity (Python round() is ties-to-even: NOT used)
    if _odd(x): return x
    f = float(math.floor(x))
    r = f + 1.0 if (x - f) >= 0.5 else f
    return math.copysign(0.0, -1.0) if r == 0 and x < 0 else r      # JS: Math.round(-0.4) is -0
def _abs(x): return math.fabs(x)
def _sign(x):
    if x > 0: return 1.0
    if x < 0: return -1.0
    return x                                                           # +0, -0, NaN unchanged
def _sqrt(x): return math.nan if x < 0 else math.sqrt(x)           # math.sqrt raises for negatives; JS gives NaN
def _max(a, b):
    if a != a or b != b: return math.nan                               # Python max() would not give NaN
    if a == 0 and b == 0: return a if math.copysign(1.0, a) > 0 else b # +0 is bigger than -0
    return a if a > b else b
def _min(a, b):
    if a != a or b != b: return math.nan
    if a == 0 and b == 0: return a if math.copysign(1.0, a) < 0 else b # -0 is smaller than +0
    return a if a < b else b
def area(w, h):
    return (w * h)

def isBig(x):
    return ((x < (1000000000.0)) if (x > (1000.0)) else False)
