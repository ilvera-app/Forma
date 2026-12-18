"""MUST-FAIL control: Python float() is not JavaScript Number()."""
from readr_rt import JSError


def divide(a, b):
    if b == 0:
        raise JSError('Error', 'division by zero')
    return a / b


def parse_positive(s):
    try:
        n = float(s)
    except ValueError:
        raise JSError('TypeError', 'not a number: ' + s)
    if n <= 0:
        raise JSError('RangeError', 'not positive: ' + str(n))
    return n


def require_name(u):
    return u['name'].upper()


def check_age(age):
    if age != int(age) if age == age and abs(age) != float('inf') else True:
        raise JSError('ValidationError', 'age must be whole')
    if age < 0 or age > 150:
        raise JSError('ValidationError', 'age out of range: ' + str(int(age)))
    return 'adult' if age >= 18 else 'minor'


def repeat_text(s, n):
    return s * int(n) if n == n and n < 1e6 else ''
