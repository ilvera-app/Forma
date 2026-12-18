"""MUST-FAIL control: 0 - x is not -x (loses -0); str round trip through UTF-8 drops lone surrogates."""


def echo_num(x):
    return x


def echo_str(s):
    return s.encode('utf-8', 'replace').decode('utf-8')


def echo_list(a):
    return a


def echo_rec(r):
    return r


def negate(x):
    return 0 - x
