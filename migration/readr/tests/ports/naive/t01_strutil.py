"""MUST-FAIL control: natural-looking but naive Python (counts code points, not UTF-16 units)."""
import re
SEP = '-'
SMALL_WORDS = ['a', 'an', 'the', 'of']


def slugify(s):
    out = re.sub(r'[^a-z0-9]+', '-', s.lower())
    return out.strip('-')


def capitalize(s):
    return s[:1].upper() + s[1:]


def title_case(s):
    return ' '.join(w.lower() if (i > 0 and w.lower() in SMALL_WORDS) else capitalize(w) for i, w in enumerate(s.split(' ')))


def truncate(s, mx):
    if len(s) <= mx:
        return s
    if mx < 3:
        return '.' * int(max(0, mx))
    return s[:int(mx) - 3] + '...'
