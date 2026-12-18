"""MUST-FAIL control: Python ints do not wrap at 32 bits."""
import math


def toUint32(x):
    return int(x) % (1 << 32) if math.isfinite(x) else 0


def toInt32(x):
    return int(x) if math.isfinite(x) else 0


def popcount(x):
    return bin(toUint32(x)).count('1')


def isPowerOfTwo(x):
    v = toInt32(x)
    return v > 0 and (v & (v - 1)) == 0


def rotl(x, k):
    s = int(k) % 32 if math.isfinite(k) else 0
    v = toUint32(x)
    return ((v << s) | (v >> (32 - s))) & 0xffffffff
