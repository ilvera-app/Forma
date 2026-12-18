"""MUST-FAIL control: Python number formatting instead of JavaScript's."""
import math
UNITS = ['B', 'KB', 'MB', 'GB', 'TB']


def format_money(x):
    if not math.isfinite(x):
        return 'n/a'
    return ('-$' if x < 0 else '$') + format(abs(x), '.2f')


def pad2(n):
    return str(n).rjust(2, '0')


def format_duration(ms):
    if not (ms >= 0) or math.isinf(ms):
        return 'invalid'
    total = int(ms // 1000)
    h, m, s = total // 3600, (total % 3600) // 60, total % 60
    return f'{h}:{m:02d}:{s:02d}' if h > 0 else f'{m}:{s:02d}'


def format_bytes(n):
    i, v = 0, n
    while v >= 1024 and i < 4:
        v /= 1024
        i += 1
    return (str(v) if i == 0 else format(v, '.1f')) + ' ' + UNITS[i]


def num_to_text(x):
    return str(x)
