"""MUST-FAIL control: slicing by code points instead of UTF-16 units."""
import math


def min_max(a):
    return [min(a, default=math.inf), max(a, default=-math.inf)]


def swap(p):
    return [p[1], p[0]]


def split_at(s, i):
    i = int(i) if i == i and abs(i) != math.inf else 0
    return [s[:i], s[i:]]


def partition(a, pivot):
    return [[x for x in a if x < pivot], [x for x in a if not x < pivot]]
