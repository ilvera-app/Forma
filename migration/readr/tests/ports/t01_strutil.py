"""Hand-written Python port of tests/t01_strutil.ts (correct port: must give 0 mismatches)."""
import re
from readr_rt import utf16, from_utf16
from jsnum import js_slice

SEP = '-'
SMALL_WORDS = ['a', 'an', 'the', 'of']


def _is_word_char(c):
    return re.search(r'[A-Za-z0-9]', c) is not None


def slugify(s):
    out = ''
    last_sep = True
    for c in s.lower():
        if _is_word_char(c):
            out += c
            last_sep = False
        elif not last_sep:
            out += SEP
            last_sep = True
    return out[:-1] if out.endswith(SEP) else out


def capitalize(s):
    u = utf16(s)
    if not u:
        return s
    return from_utf16(u[:1]).upper() + from_utf16(u[1:])


def title_case(s):
    ws = s.split(' ')
    return ' '.join(w.lower() if (i > 0 and w.lower() in SMALL_WORDS) else capitalize(w) for i, w in enumerate(ws))


def truncate(s, mx):
    u = utf16(s)
    if len(u) <= mx:
        return s
    if mx < 3:
        return '.' * int(max(0.0, mx))
    return from_utf16(js_slice(u, 0, mx - 3)) + '...'
