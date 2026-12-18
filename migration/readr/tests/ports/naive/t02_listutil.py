"""MUST-FAIL control: naive Python list helpers."""
import math
from readr_rt import JSError


def chunk(arr, size):
    if size < 1:
        raise JSError('RangeError', 'size must be at least 1')
    n = int(size)
    return [arr[i:i + n] for i in range(0, len(arr), n)]


def uniq(arr):
    return list(dict.fromkeys(arr))


def flatten(arrs):
    return [x for a in arrs for x in a]


def sum(arr):  # noqa: A001
    return math.fsum(arr)


def last(arr):
    return arr[-1] if arr else None


def zip(a, b):  # noqa: A001
    return [[a[i], b[i]] for i in range(min(len(a), len(b)))]
