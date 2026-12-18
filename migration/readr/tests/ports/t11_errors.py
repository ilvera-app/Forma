"""Hand-written Python port of tests/t11_errors.ts (JSError = an error the code throws itself)."""
import math
from readr_rt import JSError, EngineError, utf16
from jsnum import js_to_number, js_str, is_integer, to_int_or_inf

MAX_STRING_UNITS = (1 << 29) - 24   # V8 string length limit


def divide(a, b):
    if b == 0:
        raise JSError('Error', 'division by zero')
    return a / b


def parse_positive(s):
    n = js_to_number(s)
    if n != n:
        raise JSError('TypeError', 'not a number: ' + s)
    if n <= 0:
        raise JSError('RangeError', 'not positive: ' + js_str(n))
    return n


def require_name(u):
    return u['name'].upper()


def check_age(age):
    if not is_integer(age):
        raise JSError('ValidationError', 'age must be whole')
    if age < 0 or age > 150:
        raise JSError('ValidationError', 'age out of range: ' + js_str(age))
    return 'adult' if age >= 18 else 'minor'


def repeat_text(s, n):
    k = to_int_or_inf(n)
    if k < 0 or k == math.inf:
        raise EngineError('RangeError')
    if k == 0 or s == '':
        return ''
    if len(utf16(s)) * k > MAX_STRING_UNITS:
        raise EngineError('RangeError')
    return s * int(k)
