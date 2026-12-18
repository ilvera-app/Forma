"""Hand-written Python port of tests/t02_listutil.ts."""
import math
from readr_rt import JSError


def chunk(arr, size):
    if not (size >= 1):
        raise JSError('RangeError', 'size must be at least 1')
    if math.isinf(size):
        return [arr[:]] if arr else []
    n = int(math.floor(size))
    return [arr[i:i + n] for i in range(0, len(arr), n)]


def uniq(arr):
    out, seen, seen_nan = [], set(), False
    for x in arr:
        if x != x:
            if not seen_nan:
                seen_nan = True
                out.append(x)
        elif x not in seen:      # 0.0 and -0.0 are the same key, like a JS Set
            seen.add(x)
            out.append(x)
    return out


def flatten(arrs):
    out = []
    for a in arrs:
        out.extend(a)
    return out


def sum(arr):  # noqa: A001  (same name as the TS export)
    s = 0.0
    for x in arr:
        s += x
    return s


def last(arr):
    return arr[-1] if arr else None


def zip(a, b):  # noqa: A001
    return [[a[i], b[i]] for i in range(min(len(a), len(b)))]
