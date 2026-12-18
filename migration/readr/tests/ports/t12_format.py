"""Hand-written Python port of tests/t12_format.ts (JavaScript number-to-text rules)."""
import math
from jsnum import js_to_fixed, js_str, js_floor, js_div, js_mod

UNITS = ['B', 'KB', 'MB', 'GB', 'TB']


def format_money(x):
    if not math.isfinite(x):
        return 'n/a'
    neg = x < 0
    s = js_to_fixed(abs(x), 2)
    return ('-$' if neg else '$') + s


def pad2(n):
    s = js_str(n)
    return s if len(s) >= 2 else '0' * (2 - len(s)) + s


def format_duration(ms):
    if not (ms >= 0):
        return 'invalid'
    total = js_floor(js_div(ms, 1000.0))
    h = js_floor(js_div(total, 3600.0))
    m = js_floor(js_div(js_mod(total, 3600.0), 60.0))
    s = js_mod(total, 60.0)
    if h > 0:
        return js_str(h) + ':' + pad2(m) + ':' + pad2(s)
    return js_str(m) + ':' + pad2(s)


def format_bytes(n):
    i = 0
    v = n
    while v >= 1024 and i < len(UNITS) - 1:
        v /= 1024
        i += 1
    return (js_str(v) if i == 0 else js_to_fixed(v, 1)) + ' ' + UNITS[i]


def num_to_text(x):
    return js_str(x)
