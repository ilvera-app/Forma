"""PYPRINT (lang2): the v1 printers (object -> TypeScript or Python text) taken out of model/v1_apply.py, plus built-in Math calls.
Used by lang2/v1_apply.py and by the independent check py_check.js.
   python pyprint.py ROWS.json OUT.py OUT.ts      (rows: [{id, ptypes, ret, obj}]; functions are named f<id>, parameters p0, p1, ...)
JavaScript meaning is kept exactly in Python by helper functions (_div, _mod, _floor, ...); TypeScript calls Math.* directly."""
import sys, json, math

def num_lit(v, py):
    if v != v: return 'math.nan' if py else 'NaN'
    if math.isinf(v): return ('math.inf' if v > 0 else '(-math.inf)') if py else ('Infinity' if v > 0 else '(-Infinity)')
    if v == 0 and math.copysign(1, v) < 0: return '(-0.0)' if py else '(-0)'
    return '(' + repr(float(v)) + ')' if py else '(' + (repr(int(v)) if v == int(v) and abs(v) < 1e21 else repr(v)) + ')'

PYCALL = {'floor': '_floor', 'ceil': '_ceil', 'round': '_round', 'trunc': '_trunc', 'abs': '_abs', 'sign': '_sign', 'sqrt': '_sqrt', 'min': '_min', 'max': '_max'}

def pr(t, names, py):
    k = t['k']
    if k == 'param': return names[t['i']]
    if k == 'num': return num_lit(t['v'], py)
    if k == 'bool': return ('True' if t['v'] else 'False') if py else ('true' if t['v'] else 'false')
    if k == 'neg': return '(-' + pr(t['a'], names, py) + ')'
    if k == 'not': return '(not ' + pr(t['a'], names, py) + ')' if py else '(!' + pr(t['a'], names, py) + ')'
    if k == 'bin':
        a, b = pr(t['a'], names, py), pr(t['b'], names, py)
        if py and t['o'] == '/': return '_div(%s, %s)' % (a, b)
        if py and t['o'] == '%': return '_mod(%s, %s)' % (a, b)
        return '(%s %s %s)' % (a, t['o'], b)
    if k == 'cmp':
        o = t['o']; o = ('==' if o == '===' else '!=') if py and o in ('===', '!==') else o
        return '(%s %s %s)' % (pr(t['a'], names, py), o, pr(t['b'], names, py))
    if k == 'ite':
        c, a, b = pr(t['c'], names, py), pr(t['a'], names, py), pr(t['b'], names, py)
        return '(%s if %s else %s)' % (a, c, b) if py else '(%s ? %s : %s)' % (c, a, b)
    if k == 'call':
        args = [pr(t['a'], names, py)] + ([pr(t['b'], names, py)] if 'b' in t else [])
        return '%s(%s)' % (PYCALL[t['f']] if py else 'Math.' + t['f'], ', '.join(args))
    raise ValueError(k)

PYPRE = '''import math
def _div(a, b):
    try: return a / b
    except ZeroDivisionError:
        if a != a or a == 0: return math.nan
        return math.copysign(math.inf, a) * math.copysign(1.0, b)
def _mod(a, b):
    if b == 0 or a != a or b != b or math.isinf(a): return math.nan
    if math.isinf(b): return a
    return math.fmod(a, b)
def _odd(x): return x != x or math.isinf(x) or x == 0          # NaN, +-infinity, +-0 come back unchanged from floor/ceil/trunc/round
def _floor(x): return x if _odd(x) else float(math.floor(x))
def _ceil(x):
    if _odd(x): return x
    r = float(math.ceil(x))
    return math.copysign(0.0, -1.0) if r == 0 and x < 0 else r      # JS: Math.ceil(-0.3) is -0
def _trunc(x): return x if _odd(x) else math.copysign(float(math.trunc(x)), x)   # JS: Math.trunc(-0.3) is -0
def _round(x):                                                         # JS: nearest integer, ties toward +infinity (Python round() is ties-to-even: NOT used)
    if _odd(x): return x
    f = float(math.floor(x))
    r = f + 1.0 if (x - f) >= 0.5 else f
    return math.copysign(0.0, -1.0) if r == 0 and x < 0 else r      # JS: Math.round(-0.4) is -0
def _abs(x): return math.fabs(x)
def _sign(x):
    if x > 0: return 1.0
    if x < 0: return -1.0
    return x                                                           # +0, -0, NaN unchanged
def _sqrt(x): return math.nan if x < 0 else math.sqrt(x)           # math.sqrt raises for negatives; JS gives NaN
def _max(a, b):
    if a != a or b != b: return math.nan                               # Python max() would not give NaN
    if a == 0 and b == 0: return a if math.copysign(1.0, a) > 0 else b # +0 is bigger than -0
    return a if a > b else b
def _min(a, b):
    if a != a or b != b: return math.nan
    if a == 0 and b == 0: return a if math.copysign(1.0, a) < 0 else b # -0 is smaller than +0
    return a if a < b else b
'''

# CONTROL ONLY: PYPRINT_NAIVE=<name> swaps in the obvious-but-wrong Python for one helper; the check must then fail.
NAIVE = {
    'round': 'def _round(x): return x if _odd(x) else float(round(x))',          # banker's rounding
    'round2': 'def _round(x): return x if _odd(x) else float(math.floor(x + 0.5))',  # floor(x+0.5): wrong at 0.49999999999999994, loses -0
    'ceil': 'def _ceil(x): return x if _odd(x) else float(math.ceil(x))',          # loses -0
    'trunc': 'def _trunc(x): return x if _odd(x) else float(int(x))',              # loses -0
    'floor': 'def _floor(x): return x if _odd(x) else float(int(x))',              # int() truncates
    'sign': 'def _sign(x): return 0.0 if x == 0 or x != x else math.copysign(1.0, x)',
    'sqrt': 'def _sqrt(x): return math.sqrt(abs(x))',
    'max': 'def _max(a, b): return max(a, b)',
    'min': 'def _min(a, b): return min(a, b)',
    'abs': 'def _abs(x): return x if x >= 0 else -x',                              # abs(-0) stays -0
}
import os
if os.environ.get('PYPRINT_NAIVE'): PYPRE += NAIVE[os.environ['PYPRINT_NAIVE']] + '\n'

def print_py(name, names, obj):
    return 'def %s(%s):\n    return %s\n' % (name, ', '.join(names), pr(obj, names, True))

def print_ts(name, names, sig, ret, obj, exported=False):
    return '%sfunction %s(%s): %s {\n  return %s;\n}' % ('export ' if exported else '', name, ', '.join('%s: %s' % (n, s) for n, s in zip(names, sig)), ret, pr(obj, names, False))

def dec_num(o):
    if isinstance(o, dict):
        if '$num' in o: return float(o['$num'].replace('Infinity', 'inf'))
        return {k: dec_num(v) for k, v in o.items()}
    if isinstance(o, list): return [dec_num(v) for v in o]
    return o

if __name__ == '__main__':
    rows = dec_num(json.load(open(sys.argv[1], encoding='utf8')))
    py, tsx = [PYPRE], []
    for r in rows:
        names = ['p%d' % i for i in range(len(r['ptypes']))]
        sig = ['number' if t == 'num' else 'boolean' for t in r['ptypes']]
        py.append(print_py('f%d' % r['id'], names, r['obj']))
        tsx.append(print_ts('f%d' % r['id'], names, sig, 'number' if r['ret'] == 'num' else 'boolean', r['obj']))
    open(sys.argv[2], 'w', encoding='utf8').write('\n'.join(py))
    open(sys.argv[3], 'w', encoding='utf8').write('\n'.join(tsx) + '\n')
    print('pyprint: %d functions printed to Python and TypeScript' % len(rows))
