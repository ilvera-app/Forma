"""Hand-written Python port of tests/t20_bits.ts (32-bit integer rules)."""
from jsnum import to_int32 as _i32, to_uint32 as _u32


def toUint32(x):
    return _u32(x)


def toInt32(x):
    return _i32(x)


def popcount(x):
    return bin(_u32(x)).count('1')


def isPowerOfTwo(x):
    v = _i32(x)
    return v > 0 and (v & (v - 1)) == 0


def rotl(x, k):
    s = _i32(k) & 31
    return ((_i32(x) << s) | (_u32(x) >> ((32 - s) & 31))) & 0xffffffff
