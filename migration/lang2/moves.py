"""THE MOVE LIST.  The model never writes text.  It fills the next open hole of the object, one node at a time.
A hole has a type ('n' number, 'b' true/false).  A move says what node goes in the hole; that node's children are new holes.
Only moves whose result type equals the hole's type are legal -- so a type-wrong object cannot be built.
LANG2 COPY: adds 9 built-in Math moves (FLOOR CEIL ROUND TRUNC ABS SIGN SQRT: number -> number; MIN MAX: number, number -> number).
They are added at the END, so the 30 old move ids 0..29 are unchanged (old checkpoints have 30 outputs and never produce them)."""
import math, json

# name: (result type, child types)
MOVES = {
    'P0': ('?', []), 'P1': ('?', []), 'P2': ('?', []), 'P3': ('?', []), 'P4': ('?', []), 'P5': ('?', []), 'P6': ('?', []), 'P7': ('?', []),
    'LIT': ('n', []), 'NAN': ('n', []), 'INF': ('n', []), 'TRUE': ('b', []), 'FALSE': ('b', []),
    'NEG': ('n', ['n']), 'NOT': ('b', ['b']),
    'ADD': ('n', ['n', 'n']), 'SUB': ('n', ['n', 'n']), 'MUL': ('n', ['n', 'n']), 'DIV': ('n', ['n', 'n']), 'MOD': ('n', ['n', 'n']),
    'LT': ('b', ['n', 'n']), 'LE': ('b', ['n', 'n']), 'GT': ('b', ['n', 'n']), 'GE': ('b', ['n', 'n']),
    'EQN': ('b', ['n', 'n']), 'NEN': ('b', ['n', 'n']), 'EQB': ('b', ['b', 'b']), 'NEB': ('b', ['b', 'b']),
    'ITEN': ('n', ['b', 'n', 'n']), 'ITEB': ('b', ['b', 'b', 'b']),
    # lang2: built-in Math calls
    'FLOOR': ('n', ['n']), 'CEIL': ('n', ['n']), 'ROUND': ('n', ['n']), 'TRUNC': ('n', ['n']), 'ABS': ('n', ['n']), 'SIGN': ('n', ['n']), 'SQRT': ('n', ['n']),
    'MIN': ('n', ['n', 'n']), 'MAX': ('n', ['n', 'n']),
}
CALL1 = {'floor': 'FLOOR', 'ceil': 'CEIL', 'round': 'ROUND', 'trunc': 'TRUNC', 'abs': 'ABS', 'sign': 'SIGN', 'sqrt': 'SQRT'}
CALL2 = {'min': 'MIN', 'max': 'MAX'}
UNCALL = {v: k for k, v in list(CALL1.items()) + list(CALL2.items())}
NAMES = list(MOVES)
ID = {n: i for i, n in enumerate(NAMES)}
NM = len(NAMES)
BIN = {'+': 'ADD', '-': 'SUB', '*': 'MUL', '/': 'DIV', '%': 'MOD'}
CMP = {'<': 'LT', '<=': 'LE', '>': 'GT', '>=': 'GE'}
UNBIN = {v: k for k, v in BIN.items()}
UNCMP = {v: k for k, v in CMP.items()}
MAXP = 8

def num(v):
    if isinstance(v, dict) and '$num' in v: return float(v['$num'].replace('Infinity', 'inf'))
    return v

def obj_to_moves(t):
    """object (lifter JSON) -> list of (move, value or None), pre-order."""
    out = []
    def go(t):
        k = t['k']
        if k == 'param': out.append(('P%d' % t['i'], None))
        elif k == 'num':
            v = num(t['v'])
            if isinstance(v, float) and math.isnan(v): out.append(('NAN', None))
            elif isinstance(v, float) and math.isinf(v): out.append(('INF', v))     # sign kept in the value
            else: out.append(('LIT', float(v)))
        elif k == 'bool': out.append(('TRUE' if t['v'] else 'FALSE', None))
        elif k == 'neg': out.append(('NEG', None)); go(t['a'])
        elif k == 'not': out.append(('NOT', None)); go(t['a'])
        elif k == 'bin': out.append((BIN[t['o']], None)); go(t['a']); go(t['b'])
        elif k == 'cmp':
            if t['o'] in CMP: m = CMP[t['o']]
            elif t['a']['t'] == 'bool': m = 'EQB' if t['o'] == '===' else 'NEB'
            else: m = 'EQN' if t['o'] == '===' else 'NEN'
            out.append((m, None)); go(t['a']); go(t['b'])
        elif k == 'ite': out.append(('ITEN' if t['t'] == 'num' else 'ITEB', None)); go(t['c']); go(t['a']); go(t['b'])
        elif k == 'call' and t['f'] in CALL1: out.append((CALL1[t['f']], None)); go(t['a'])
        elif k == 'call' and t['f'] in CALL2: out.append((CALL2[t['f']], None)); go(t['a']); go(t['b'])
        else: raise ValueError(k)
    go(t)
    return out

class Builder:
    """The legality machine: which hole is next, and which moves are legal there."""
    def __init__(self, root_type, ptypes):
        self.stack = [root_type]            # open holes, next one on top
        self.ptypes = ptypes                # 'n'/'b' per parameter
        self.moves = []
        self.parents = [(-1, 0)]            # (move id of parent, child index) for each open hole
    def done(self): return not self.stack
    def hole(self): return self.stack[-1]
    def parent(self): return self.parents[-1]
    def legal(self, name):
        if self.done(): return False
        h = self.hole()
        if name.startswith('P') and name[1:].isdigit():
            i = int(name[1:]); return i < len(self.ptypes) and self.ptypes[i] == h
        return MOVES[name][0] == h
    def legal_mask(self):
        return [1 if self.legal(n) else 0 for n in NAMES]
    def apply(self, name, val=None):
        if not self.legal(name): raise ValueError('illegal move %s in a %s-hole' % (name, self.hole() if self.stack else 'closed'))
        self.stack.pop(); self.parents.pop()
        kids = MOVES[name][1]
        for ci in range(len(kids) - 1, -1, -1):
            self.stack.append(kids[ci]); self.parents.append((ID[name], ci))
        self.moves.append((name, val))

def moves_to_obj(moves, ptypes, root_type='n'):
    """replay moves with the legality machine, rebuild the object (same JSON shape as the lifter's)."""
    b = Builder(root_type, ptypes)
    for name, val in moves: b.apply(name, val)
    if not b.done(): raise ValueError('holes left open')
    pos = [0]
    def go():
        name, val = moves[pos[0]]; pos[0] += 1
        if name[0] == 'P' and name[1:].isdigit(): i = int(name[1:]); return {'k': 'param', 'i': i, 't': 'num' if ptypes[i] == 'n' else 'bool'}
        if name == 'LIT': return {'k': 'num', 'v': val, 't': 'num'}
        if name == 'NAN': return {'k': 'num', 'v': float('nan'), 't': 'num'}
        if name == 'INF': return {'k': 'num', 'v': val if val is not None else float('inf'), 't': 'num'}
        if name == 'TRUE': return {'k': 'bool', 'v': True, 't': 'bool'}
        if name == 'FALSE': return {'k': 'bool', 'v': False, 't': 'bool'}
        if name == 'NEG': return {'k': 'neg', 'a': go(), 't': 'num'}
        if name == 'NOT': return {'k': 'not', 'a': go(), 't': 'bool'}
        if name in UNBIN: a = go(); c = go(); return {'k': 'bin', 'o': UNBIN[name], 'a': a, 'b': c, 't': 'num'}
        if name in UNCMP: a = go(); c = go(); return {'k': 'cmp', 'o': UNCMP[name], 'a': a, 'b': c, 't': 'bool'}
        if name in ('EQN', 'EQB', 'NEN', 'NEB'):
            a = go(); c = go(); return {'k': 'cmp', 'o': '===' if name[0] == 'E' else '!==', 'a': a, 'b': c, 't': 'bool'}
        if name in UNCALL:
            f = UNCALL[name]
            if f in CALL1: return {'k': 'call', 'f': f, 'a': go(), 't': 'num'}
            a = go(); c = go(); return {'k': 'call', 'f': f, 'a': a, 'b': c, 't': 'num'}
        if name in ('ITEN', 'ITEB'):
            c = go(); a = go(); d = go(); return {'k': 'ite', 'c': c, 'a': a, 'b': d, 't': 'num' if name == 'ITEN' else 'bool'}
        raise ValueError(name)
    return go()

def same_obj(a, b):
    """structural equality (numbers compared as doubles, NaN equals NaN)."""
    if a['k'] != b['k']: return False
    k = a['k']
    if k == 'param': return a['i'] == b['i']
    if k in ('num', 'bool'):
        x, y = num(a['v']), num(b['v'])
        if isinstance(x, float) and isinstance(y, float) and math.isnan(x) and math.isnan(y): return True
        return x == y and (math.copysign(1, x) == math.copysign(1, y) if isinstance(x, (int, float)) and x == 0 else True)
    if k in ('neg', 'not'): return same_obj(a['a'], b['a'])
    if k in ('bin', 'cmp'): return a['o'] == b['o'] and same_obj(a['a'], b['a']) and same_obj(a['b'], b['b'])
    if k == 'ite': return same_obj(a['c'], b['c']) and same_obj(a['a'], b['a']) and same_obj(a['b'], b['b'])
    if k == 'call':
        if a['f'] != b['f']: return False
        return same_obj(a['a'], b['a']) and (('b' not in a and 'b' not in b) or ('b' in a and 'b' in b and same_obj(a['b'], b['b'])))

def size(t):
    k = t['k']
    if k in ('param', 'num', 'bool'): return 1
    if k in ('neg', 'not'): return 1 + size(t['a'])
    if k in ('bin', 'cmp'): return 1 + size(t['a']) + size(t['b'])
    if k == 'call': return 1 + size(t['a']) + (size(t['b']) if 'b' in t else 0)
    return 1 + size(t['c']) + size(t['a']) + size(t['b'])

# ----- evaluation with the same meaning as JavaScript doubles (checked against node by the DIFF test) -----
def js_div(a, b):
    try: return a / b
    except ZeroDivisionError:
        if a == 0 or a != a: return float('nan')
        return math.copysign(float('inf'), a) * math.copysign(1.0, b)
def js_mod(a, b):
    if b == 0 or a != a or b != b or math.isinf(a): return float('nan')
    if math.isinf(b): return a
    return math.fmod(a, b)
def evaluate(t, a):
    k = t['k']
    if k == 'param': return a[t['i']]
    if k in ('num', 'bool'): return num(t['v'])
    if k == 'neg': return -evaluate(t['a'], a)
    if k == 'not': return not evaluate(t['a'], a)
    if k == 'bin':
        x, y = evaluate(t['a'], a), evaluate(t['b'], a); o = t['o']
        return x + y if o == '+' else x - y if o == '-' else x * y if o == '*' else js_div(x, y) if o == '/' else js_mod(x, y)
    if k == 'cmp':
        x, y = evaluate(t['a'], a), evaluate(t['b'], a); o = t['o']
        return {'<': x < y, '<=': x <= y, '>': x > y, '>=': x >= y, '===': x == y, '!==': x != y}[o]
    if k == 'ite': return evaluate(t['a'], a) if evaluate(t['c'], a) else evaluate(t['b'], a)
    if k == 'call':
        x = evaluate(t['a'], a)
        return JS_MATH[t['f']](x, evaluate(t['b'], a)) if 'b' in t else JS_MATH[t['f']](x)
    raise ValueError(k)

# lang2: JavaScript Math meaning in Python (written separately from the printers' helpers; checked against node by py_check.js)
def _finite(x): return x == x and x not in (math.inf, -math.inf)
def _zero_sign_like(r, x): return math.copysign(0.0, x) if r == 0 else r     # an integer result 0 keeps the sign of x (JS: ceil/trunc/round of small negatives is -0)
def js_floor(x): return float(math.floor(x)) if _finite(x) and x != 0 else x
def js_ceil(x): return _zero_sign_like(float(math.ceil(x)), x) if _finite(x) and x != 0 else x
def js_trunc(x): return _zero_sign_like(float(math.trunc(x)), x) if _finite(x) and x != 0 else x
def js_round(x):
    if not _finite(x) or x == 0: return x
    lo = float(math.floor(x))                     # exact
    return _zero_sign_like(lo + 1.0 if x - lo >= 0.5 else lo, x)   # x - lo is exact; ties go up (toward +infinity)
def js_sign(x): return x if x == 0 or x != x else (1.0 if x > 0 else -1.0)
def js_sqrt(x): return x if x == 0 or x != x else (math.nan if x < 0 else math.sqrt(x))
def js_max(x, y):
    if x != x or y != y: return math.nan
    if x == 0 and y == 0: return 0.0 if (math.copysign(1.0, x) > 0 or math.copysign(1.0, y) > 0) else -0.0
    return x if x > y else y
def js_min(x, y):
    if x != x or y != y: return math.nan
    if x == 0 and y == 0: return -0.0 if (math.copysign(1.0, x) < 0 or math.copysign(1.0, y) < 0) else 0.0
    return x if x < y else y
JS_MATH = {'floor': js_floor, 'ceil': js_ceil, 'round': js_round, 'trunc': js_trunc, 'abs': abs, 'sign': js_sign, 'sqrt': js_sqrt, 'min': js_min, 'max': js_max}
