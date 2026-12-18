"""Hand-written Python port of tests/t13_tuple.ts."""
import math
from readr_rt import utf16, from_utf16
from jsnum import js_slice


def min_max(a):
    lo, hi = math.inf, -math.inf
    for x in a:
        if x < lo:
            lo = x
        if x > hi:
            hi = x
    return [lo, hi]


def swap(p):
    return [p[1], p[0]]


def split_at(s, i):
    u = utf16(s)
    return [from_utf16(js_slice(u, 0, i)), from_utf16(js_slice(u, i))]


def partition(a, pivot):
    lo, hi = [], []
    for x in a:
        (lo if x < pivot else hi).append(x)
    return [lo, hi]
