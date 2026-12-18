"""MUST-FAIL control: Python round() (banker's), min/max without NaN rules, int sign."""
import math


def clamp(x, lo, hi):
    return min(max(x, lo), hi)


def lerp(a, b, t):
    return a + (b - a) * t


def round_to(x, digits):
    try:
        return round(x, int(digits))
    except (OverflowError, ValueError):
        return x


def is_prime(n):
    if n != n or n < 2 or n != int(n) if math.isfinite(n) else True:
        return False
    if n > 1e7:
        return False
    return all(n % d for d in range(2, int(math.isqrt(int(n))) + 1))


def gcd(a, b):
    if not (math.isfinite(a) and math.isfinite(b)):
        return math.nan
    return float(math.gcd(int(a), int(b)))


def sign3(x):
    return (x > 0) - (x < 0)
