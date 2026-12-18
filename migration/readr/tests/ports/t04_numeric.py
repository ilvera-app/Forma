"""Hand-written Python port of tests/t04_numeric.ts."""
import math
from jsnum import js_min, js_max, js_pow, js_round, js_div, js_trunc, js_mod, is_integer


def clamp(x, lo, hi):
    return js_min(js_max(x, lo), hi)


def lerp(a, b, t):
    return a + (b - a) * t


def round_to(x, digits):
    f = js_pow(10.0, digits)
    return js_div(js_round(x * f), f)


def is_prime(n):
    if not is_integer(n) or n < 2:
        return False
    if n > 1e7:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


def gcd(a, b):
    a = abs(js_trunc(a))
    b = abs(js_trunc(b))
    if not math.isfinite(a) or not math.isfinite(b):
        return math.nan
    steps = 0
    while b != 0:
        old = steps
        steps += 1
        if not old < 2000:
            break
        t = js_mod(a, b)
        a, b = b, t
    return a


def sign3(x):
    return 1.0 if x > 0 else -1.0 if x < 0 else x
