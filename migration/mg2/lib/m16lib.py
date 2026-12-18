"""m16lib.py: typed tree grammar (the concept vocabulary), parse true expressions into token trees, build expressions back,
spec encoder (signature + statements + visible rows), legal-token masks. numpy only."""
import json, math, re, zlib
import numpy as np

# ---------------------------------------------------------------- types (M17: keys are strings; unions U<..> via sorts.py)
from sorts import sk as _sk, fieldsof, UMEM, ANYKEY, tagof, OPQ, OPKEY
def tk(t):
    if isinstance(t, str) and t != 'any': return t
    return _sk(t)
TOBJ = {}            # key -> True (registry of known type keys)
def reg(t):
    k = tk(t); TOBJ.setdefault(k, True); return k
def regk(k): TOBJ.setdefault(k, True)
def elem(k): return k[2:-1]
def lst(k): return 'L<' + k + '>'
def fields(k): return fieldsof(k)
def isU(k): return k.startswith('U<')
TAGS = ['num', 'str', 'bool', 'list', 'rec', 'null', 'absent', 'fn', 'cls', 'map', 'set', 'big']

# ---------------------------------------------------------------- values from wire format
class _Sing:
    def __init__(self, n): self.n = n
    def __repr__(self): return self.n
NULLO = _Sing('null'); ABSO = _Sing('absent')
def dec(v):
    if isinstance(v, dict):
        if '$num' in v:
            x = v['$num']
            return {'NaN': float('nan'), 'Infinity': float('inf'), '-Infinity': float('-inf'), '-0': -0.0}.get(x, float(x))
        if '$null' in v: return NULLO
        if '$absent' in v: return ABSO
        if '$rec' in v: return {k: dec(x) for k, x in v['$rec'].items()}
        return {k: dec(x) for k, x in v.items()}
    if isinstance(v, list): return [dec(x) for x in v]
    if isinstance(v, int) and not isinstance(v, bool): return float(v)
    return v

# ---------------------------------------------------------------- vocabulary
import os
try: EXTRA_STR = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'extra_str.json')))
except Exception: EXTRA_STR = []
NUMLITS = ['0', '1', '2', '3', '-1', '10', '0.5', '4', '100', '12', '5', '60', '0.25', '7'] + ['-2', '8', '9', '20', '24', '255', '1000', '1.5', '0.1', '6', '16', 'Infinity', '-Infinity', '32', '64', '128', '256', '36', '31', '65', '97', '122', '48', '57', '1024']
STRLITS = [' ', '-', 'a', '', ',', 'ok', ':', 'x', '#', ';'] + ['_', '.', '...', chr(10), chr(9), '$', '&', '0', 'A', 'z', ', ', '/', '<', '>', chr(39), '(', ')', '=', 'e'] + EXTRA_STR
STRLITS = list(dict.fromkeys(STRLITS))
NUMLITS = list(dict.fromkeys(NUMLITS))
MAXLIST = 6
UNARY_NUM = ['neg', 'floor']
BIN_NUM = ['add', 'sub', 'mul', 'div', 'mod']
CMP = ['lt:num', 'le:num', 'lt:str', 'le:str', 'eq:num', 'eq:str', 'eq:bool']

def _pt(a): return {'n': 'num', 's': 'str', 'b': 'bool'}.get(a) or (('L<' + _pt(a[2:-1]) + '>') if a.startswith('L<') else a)
PRIMS = {}
def _load_prims():
    import subprocess
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prims.json')
    d = json.load(open(p))
    for q in d:
        if q.get('novocab') or q.get('partial') or q['name'].startswith('o_') or q['name'] == 'm_pow': continue
        PRIMS['P:' + q['name']] = ([_pt(a) for a in q['args']], _pt(q['ret']), q['name'])
_load_prims()

OBJTOKS = ['oget', 'ohas', 'okeys', 'olen', 'THROW']
# ---- MG2 constructs (appended AFTER every old token: old ids do not move)
SEARCH_STR = ['somec', 'everyc', 'findic']; SEARCH_RNG = ['somen', 'everyn', 'findin']
COERCE = ['tonum', 'tonumU', 'tostr', 'tostrb', 'tostrU']
MAPTOKS = ['mnew', 'mget', 'mgetn', 'mset', 'msetn', 'mhas', 'mhasn', 'msize', 'mkeys']
SETTOKS = ['snew', 'sadd', 'saddn', 'shas', 'shasn', 'ssize', 'svals']
SELF1A = ['num', 'str', 'L<num>', 'L<str>', ANYKEY, 'obj']; SELF1R = ['num', 'bool', 'str', 'L<num>', 'L<str>', ANYKEY]
SELF2A = [('num', 'num'), ('str', 'str'), ('str', 'num'), ('num', 'str'), ('L<num>', 'num'), (ANYKEY, ANYKEY), ('obj', 'obj'), ('L<num>', 'L<num>'), ('str', 'L<str>')]; SELF2R = ['num', 'bool', 'str', ANYKEY]
SELFTOKS = ['SELF#' + a + '#' + r for a in SELF1A for r in SELF1R] + ['SELF#' + a + '#' + b + '#' + r for a, b in SELF2A for r in SELF2R]
LEAF2 = ('mnew', 'snew')
MSOP = {'mget': 'mget', 'mgetn': 'mget', 'mhas': 'mhas', 'mhasn': 'mhas', 'mset': 'mset', 'msetn': 'mset', 'msize': 'msize', 'mkeys': 'mkeys',
        'sadd': 'sadd', 'saddn': 'sadd', 'shas': 'shas', 'shasn': 'shas', 'ssize': 'ssize', 'svals': 'svals'}
NEWOPS_FOLD = ('foldc', 'foldn')
def is_find(t): return t.startswith('some:') or t.startswith('every:') or t.startswith('findi:') or t.startswith('find:')
OLDONLY = bool(os.environ.get('W1_OLDONLY'))
try: OLDTOKS = set(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'old_meta.json')))['toks'])
except Exception: OLDTOKS = set()

class Vocab:
    def __init__(self, recs, elems, unions=()):
        self.recs = recs; self.elems = elems; self.unions = list(unions)    # keys
        toks = []
        for i in range(6): toks.append('IN%d' % i)
        for i in range(4): toks.append('B%d' % i)
        for v in NUMLITS: toks.append('N:' + v)
        for v in STRLITS: toks.append('S:' + v)
        toks += ['LT', 'LF']
        toks += BIN_NUM + UNARY_NUM + ['slen', 'sindex'] + CMP + ['not', 'and', 'or', 'if', 'cat', 'slice', 'sat', 'lcat', 'lget', 'filter']
        toks += ['NULLV', 'ABSV']
        if 'obj' in TOBJ: toks += OBJTOKS      # W2: generic objects + failure
        toks += ['LIST%d' % n for n in range(MAXLIST + 1)]
        toks += ['llen:' + a for a in elems] + ['map:' + a for a in elems] + ['fold:' + a for a in elems]
        for r in recs:
            toks.append('REC:' + r)
            for f, _ in fields(r): toks.append('get:%s.%s' % (r, f))
        toks += ['typeis:' + g for g in TAGS]
        toks += list(PRIMS)
        ms = sorted(set(m for u in self.unions for m in UMEM[u]))
        toks += ['up:' + m for m in ms]
        toks += ['case:' + u for u in self.unions]
        self.nold = len(toks)
        if not os.environ.get('MG2_NONEW'):
            toks += ['foldc', 'foldn']
            for a in elems: toks += ['some:' + a, 'every:' + a, 'findi:' + a, 'find:' + a]
            toks += SEARCH_STR + SEARCH_RNG + COERCE + MAPTOKS + SETTOKS + SELFTOKS
        self.cursig = None
        self.toks = toks; self.id = {t: i for i, t in enumerate(toks)}; self.V = len(toks)
        self.NONE = self.V           # extra id used for "no token" in context features
        TOBJ.setdefault('U*', True); self.types = sorted(TOBJ.keys()); self.tid = {t: i for i, t in enumerate(self.types)}; self.NT = len(self.types)
        self.leaf = np.array([self.is_leaf(t) for t in toks])
        self.oldmask = np.array([t in OLDTOKS for t in toks])
        self.lits = ['N:' + v for v in NUMLITS] + ['S:' + v for v in STRLITS] + ['LT', 'LF']
        self._mc = {}

    def is_leaf(self, t):
        return t[:2] == 'IN' or (t[0] == 'B' and t[1:].isdigit()) or t[:2] in ('N:', 'S:') or t in ('LT', 'LF', 'LIST0', 'NULLV', 'ABSV', 'THROW') or t in LEAF2

    # children descriptors for token at expected type T: list of (child type key, pushed bound types or None)
    def kids(self, t, T):
        if t in ('oget', 'ohas'): return [('obj', None), ('str', None)]
        if t in ('okeys', 'olen'): return [('obj', None)]
        if t in BIN_NUM: return [('num', None), ('num', None)]
        if t in UNARY_NUM: return [('num', None)]
        if t == 'slen': return [('str', None)]
        if t == 'sindex': return [('str', None), ('str', None)]
        if t in CMP: x = t.split(':')[1]; return [(x, None), (x, None)]
        if t == 'not': return [('bool', None)]
        if t in ('and', 'or'): return [('bool', None), ('bool', None)]
        if t == 'if': return [('bool', None), (T, None), (T, None)]
        if t == 'cat': return [('str', None), ('str', None)]
        if t == 'slice': return [('str', None), ('num', None), ('num', None)]
        if t == 'sat': return [('str', None), ('num', None)]
        if t == 'lcat': return [(T, None), (T, None)]
        if t == 'lget': return [(lst(T), None), ('num', None), (T, None)]
        if t == 'filter': return [(T, None), ('bool', [elem(T)])]
        if t.startswith('LIST'): n = int(t[4:]); return [(elem(T), None)] * n
        if t.startswith('llen:'): return [(lst(t[5:]), None)]
        if t.startswith('map:'): a = t[4:]; return [(lst(a), None), (elem(T), [a])]
        if t.startswith('fold:'): a = t[5:]; return [(lst(a), None), (T, None), (T, [T, a])]
        if t in PRIMS: return [(a, None) for a in PRIMS[t][0]]
        if t == 'foldc': return [('str', None), (T, None), (T, [T, 'str'])]
        if t == 'foldn': return [('num', None), (T, None), (T, [T, 'num'])]
        if is_find(t):
            a = t.split(':', 1)[1]
            if t.startswith('find:'): return [(lst(a), None), ('bool', [a]), (a, None)]
            return [(lst(a), None), ('bool', [a])]
        if t in ('somec', 'everyc', 'findic'): return [('str', None), ('bool', ['str'])]
        if t in ('somen', 'everyn', 'findin'): return [('num', None), ('bool', ['num'])]
        if t == 'tonum': return [('str', None)]
        if t == 'tonumU' or t == 'tostrU': return [(ANYKEY, None)]
        if t == 'tostr': return [('num', None)]
        if t == 'tostrb': return [('bool', None)]
        if t in ('mget', 'mhas'): return [('map', None), ('str', None)]
        if t in ('mgetn', 'mhasn'): return [('map', None), ('num', None)]
        if t == 'mset': return [('map', None), ('str', None), (ANYKEY, None)]
        if t == 'msetn': return [('map', None), ('num', None), (ANYKEY, None)]
        if t in ('msize', 'mkeys'): return [('map', None)]
        if t in ('sadd', 'shas'): return [('set', None), ('str', None)]
        if t in ('saddn', 'shasn'): return [('set', None), ('num', None)]
        if t in ('ssize', 'svals'): return [('set', None)]
        if t.startswith('SELF#'): p = t.split('#'); return [(a, None) for a in p[1:-1]]
        if t.startswith('typeis:'): return [('U*', None)]
        if t.startswith('up:'): return [(t[3:], None)]
        if t.startswith('case:'): u = t[5:]; return [(u, None)] + [(T, [m]) for m in UMEM[u]]
        if t.startswith('REC:'): return [(ft, None) for _, ft in fields(t[4:])]
        if t.startswith('get:'): r = t[4:].rsplit('.', 1)[0]; return [(r, None)]
        return []     # leaves

    def result_ok(self, t, T):
        """can token t produce type T (leaves handled separately)"""
        if T == 'U*': return t == 'oget' or (t.startswith('get:') and isU(dict(fields(t[4:].rsplit('.', 1)[0]))[t[4:].rsplit('.', 1)[1]]))
        if t == 'oget': return T == ANYKEY
        if t == 'ohas': return T == 'bool'
        if t == 'okeys': return T == 'L<str>'
        if t == 'olen': return T == 'num'
        if t == 'THROW': return True
        if t in PRIMS: return T == PRIMS[t][1]
        if t in ('foldc', 'foldn'): return True
        if t.startswith('some:') or t.startswith('every:') or t in ('somec', 'everyc', 'somen', 'everyn'): return T == 'bool'
        if t.startswith('findi:') or t in ('findic', 'findin'): return T == 'num'
        if t.startswith('find:'): return T == t[5:]
        if t in ('tonum', 'tonumU', 'msize', 'ssize'): return T == 'num'
        if t in ('tostr', 'tostrb', 'tostrU'): return T == 'str'
        if t in ('mget', 'mgetn'): return T == ANYKEY
        if t in ('mset', 'msetn', 'mnew'): return T == 'map'
        if t in ('sadd', 'saddn', 'snew'): return T == 'set'
        if t in ('mhas', 'mhasn', 'shas', 'shasn'): return T == 'bool'
        if t in ('mkeys', 'svals'): return T == 'L<' + ANYKEY + '>'
        if t.startswith('SELF#'): return T == t.split('#')[-1] and (self.cursig == 'ALL' or (self.cursig is not None and tuple(t.split('#')[1:-1]) == self.cursig[0] and T == self.cursig[1]))
        if t.startswith('typeis:'): return T == 'bool'
        if t.startswith('up:'): return T in UMEM and t[3:] in UMEM[T]
        if t.startswith('case:'): return True
        if t in ('NULLV', 'ABSV'): return T == ('null' if t == 'NULLV' else 'absent')
        if t in BIN_NUM or t in UNARY_NUM or t in ('slen', 'sindex') or t.startswith('llen:'): return T == 'num'
        if t in CMP or t in ('not', 'and', 'or', 'LT', 'LF'): return T == 'bool'
        if t in ('cat', 'slice', 'sat'): return T == 'str'
        if t in ('if', 'lget') or t.startswith('fold:'): return True
        if t == 'lcat' or t == 'filter' or t.startswith('LIST') or t.startswith('map:'): return T.startswith('L<')
        if t.startswith('REC:'): return T == t[4:]
        if t.startswith('get:'):
            r, f = t[4:].rsplit('.', 1); return dict(fields(r))[f] == T
        return False

    def mask(self, T, scope_keys, bound_keys):
        key = (T, tuple(scope_keys), tuple(bound_keys[:4]), self.cursig)
        m = self._mc.get(key)
        if m is not None: return m
        m = np.zeros(self.V, bool)
        for i, t in enumerate(self.toks):
            if t.startswith('IN'): k = int(t[2:]); m[i] = k < len(scope_keys) and (scope_keys[k] == T or (T == 'U*' and isU(scope_keys[k])))
            elif t[0] == 'B' and t[1:].isdigit(): k = int(t[1:]); m[i] = k < len(bound_keys) and (bound_keys[k] == T or (T == 'U*' and isU(bound_keys[k])))
            elif t in ('NULLV', 'ABSV'): m[i] = T == ('null' if t == 'NULLV' else 'absent')
            elif T == 'U*': m[i] = self.result_ok(t, T) if not (t.startswith('N:') or t.startswith('S:') or t.startswith('LIST') or t in ('LT', 'LF')) else False
            elif t.startswith('N:'): m[i] = T == 'num'
            elif t.startswith('S:'): m[i] = T == 'str'
            elif t in ('LT', 'LF'): m[i] = T == 'bool'
            elif t.startswith('LIST'): m[i] = T.startswith('L<') and int(t[4:]) <= MAXLIST and (elem(T) in self.tid)
            elif t.startswith('map:') or t.startswith('fold:') or t.startswith('llen:'): m[i] = self.result_ok(t, T)
            else: m[i] = self.result_ok(t, T)
        for i, t in enumerate(self.toks):
            if m[i] and not self.is_leaf(t):
                try:
                    ds = self.kids(t, T)
                    if any(c not in self.tid for c, _ in ds) or any(x not in self.tid for _, p in ds if p for x in p): m[i] = False
                except Exception: m[i] = False
        # element-type restriction: filter/lcat/list/map only for lists, fine; map:A needs T list (ok)
        if OLDONLY: m = m & self.oldmask
        self._mc[key] = m
        leafm = m & self.leaf
        self._mc[('leaf',) + key] = leafm
        return m

    def leafmask(self, T, scope_keys, bound_keys):
        self.mask(T, scope_keys, bound_keys)
        return self._mc[('leaf', T, tuple(scope_keys), tuple(bound_keys[:4]), self.cursig)]

# ---------------------------------------------------------------- type inference + parse of true expressions
class NotInVocab(Exception): pass

def infer(e, ctx):
    op = e[0]
    if op == 'lit':
        v = e[1]
        if isinstance(v, bool): return 'bool'
        if isinstance(v, (int, float)) or (isinstance(v, dict) and '$num' in v): return 'num'
        return 'str'
    if op == 'var': return ctx[e[1]]
    if op == 'typeis': return 'bool'
    if op == 'prim': return PRIMS['P:' + e[1]][1]
    if op == 'nullv': return 'null'
    if op == 'absv': return 'absent'
    if op == 'up': return ANYKEY
    if op == 'oget': return ANYKEY
    if op == 'ohas': return 'bool'
    if op == 'okeys': return 'L<str>'
    if op == 'olen': return 'num'
    if op == 'throw': return None
    if op == 'case':
        m0, n0, b0 = e[2][0]; c2 = dict(ctx); c2[n0] = m0; return infer(b0, c2)
    if op in BIN_NUM or op in UNARY_NUM or op in ('slen', 'sindex', 'llen'): return 'num'
    if op in ('lt', 'le', 'eq', 'not', 'and', 'or'): return 'bool'
    if op in ('cat', 'slice', 'sat'): return 'str'
    if op == 'if':
        t = infer(e[2], ctx); return infer(e[3], ctx) if t is None else t
    if op == 'list': return lst(tk(e[1]))
    if op == 'lget': return elem(infer(e[1], ctx))
    if op == 'lcat': return infer(e[1], ctx)
    if op == 'filter': return infer(e[1], ctx)
    if op == 'map':
        a = infer(e[1], ctx); return lst(infer(e[3], {**ctx, e[2]: elem(a)}))
    if op == 'fold': return infer(e[2], ctx)
    if op == 'rec':
        k = 'R{' + ','.join(f + ':' + infer(x, ctx) for f, x in e[1]) + '}'; regk(k); return k
    if op == 'get':
        r = infer(e[1], ctx); return dict(fields(r))[e[2]]
    raise NotInVocab(op)


def litkey(v):
    if isinstance(v, bool): return 'LT' if v else 'LF'
    if isinstance(v, (int, float)):
        s = repr(float(v)); s = str(int(v)) if float(v) == int(v) else s
        if 'N:' + s in V_ID: return 'N:' + s
        raise NotInVocab('numlit ' + s)
    if isinstance(v, str):
        if 'S:' + v in V_ID: return 'S:' + v
        raise NotInVocab('strlit')
    if isinstance(v, dict) and '$num' in v and 'N:' + v['$num'] in V_ID: return 'N:' + v['$num']
    raise NotInVocab('lit')

V_ID = {}
def set_vocab(voc):
    global V_ID; V_ID = voc.id

def parse(e, ctx, stack, scope_names):
    """-> (tok, [children]) ; ctx name->type key ; stack list of (name,type key), top = last."""
    op = e[0]
    if op == 'lit': return (litkey(e[1]), [])
    if op == 'var':
        n = e[1]
        for i in range(len(stack) - 1, -1, -1):
            if stack[i][0] == n: return ('B%d' % (len(stack) - 1 - i), [])
        return ('IN%d' % scope_names.index(n), [])
    if op == 'typeis': return ('typeis:' + e[1], [parse(e[2], ctx, stack, scope_names)])
    if op == 'prim': return ('P:' + e[1], [parse(x, ctx, stack, scope_names) for x in e[2:]])
    if op == 'nullv': return ('NULLV', [])
    if op == 'throw': return ('THROW', [])
    if op in ('oget', 'ohas', 'okeys', 'olen'): return (op, [parse(x, ctx, stack, scope_names) for x in e[1:]])
    if op == 'absv': return ('ABSV', [])
    if op == 'up': return ('up:' + infer(e[1], full(ctx, stack)), [parse(e[1], ctx, stack, scope_names)])
    if op == 'case':
        u = infer(e[1], full(ctx, stack)); brs = e[2]
        assert [b[0] for b in brs] == UMEM[u], 'case members'
        return ('case:' + u, [parse(e[1], ctx, stack, scope_names)] + [parse(b, ctx, stack + [(nm, mk)], scope_names) for mk, nm, b in brs])
    if op in BIN_NUM or op in UNARY_NUM or op in ('slen', 'sindex', 'not', 'and', 'or', 'if', 'cat', 'slice', 'sat', 'lcat', 'lget'):
        return (op, [parse(x, ctx, stack, scope_names) for x in e[1:]])
    if op in ('lt', 'le', 'eq'):
        a = infer(e[1], full(ctx, stack)); return ('%s:%s' % (op, a), [parse(x, ctx, stack, scope_names) for x in e[1:]])
    if op == 'llen':
        a = infer(e[1], full(ctx, stack)); return ('llen:' + elem(a), [parse(e[1], ctx, stack, scope_names)])
    if op == 'list': return ('LIST%d' % (len(e) - 2), [parse(x, ctx, stack, scope_names) for x in e[2:]])
    if op == 'rec': return ('REC:' + infer(e, full(ctx, stack)), [parse(x, ctx, stack, scope_names) for _, x in e[1]])
    if op == 'get':
        r = infer(e[1], full(ctx, stack)); return ('get:%s.%s' % (r, e[2]), [parse(e[1], ctx, stack, scope_names)])
    if op == 'filter':
        a = infer(e[1], full(ctx, stack)); st = stack + [(e[2], elem(a))]
        return ('filter', [parse(e[1], ctx, stack, scope_names), parse(e[3], ctx, st, scope_names)])
    if op == 'map':
        a = infer(e[1], full(ctx, stack)); st = stack + [(e[2], elem(a))]
        return ('map:' + elem(a), [parse(e[1], ctx, stack, scope_names), parse(e[3], ctx, st, scope_names)])
    if op == 'fold':
        a = infer(e[1], full(ctx, stack)); acc = infer(e[2], full(ctx, stack)); st = stack + [(e[3], acc), (e[4], elem(a))]
        return ('fold:' + elem(a), [parse(e[1], ctx, stack, scope_names), parse(e[2], ctx, stack, scope_names), parse(e[5], ctx, st, scope_names)])
    raise NotInVocab(op)

def full(ctx, stack):
    c = dict(ctx)
    for n, t in stack: c[n] = t
    return c

def tsize(t): return 1 + sum(tsize(c) for c in t[1])

def flatten_tree(tree, voc, root_T, scope_keys):
    """teacher-forcing steps in DFS order -> list of dict(parent, gp, sib, slot, T, depth, bound(list keys), target, bag(list tok ids so far))."""
    steps = []; seq = []
    def rec(node, T, parent, gp, sib, slot, depth, bound):
        tok, kids = node
        steps.append(dict(parent=parent, gp=gp, sib=sib, slot=slot, T=T, depth=depth, bound=list(bound), target=voc.id[tok], seen=list(seq), pend=0))
        seq.append(voc.id[tok])
        ds = voc.kids(tok, T)
        assert len(ds) == len(kids), (tok, len(ds), len(kids))
        prev = voc.NONE
        for i, ((cT, push), ch) in enumerate(zip(ds, kids)):
            nb = bound if push is None else (list(reversed(push)) + bound)    # push [acc, elt]: top = last pushed = B0
            rec(ch, cT, voc.id[tok], parent, prev, min(i, 7), min(depth + 1, 15), nb)
            prev = voc.id[ch[0]]
    rec(tree, root_T, voc.NONE, voc.NONE, voc.NONE, 0, 0, [])
    return steps

# ---------------------------------------------------------------- build JSON expression from a tree (for the checker)
_uid = [0]
def build(tree, T, voc, scope, bound):
    """scope: [(name,type key)]; bound: list of (name,type) with TOP FIRST (B0 = bound[0])."""
    tok, kids = tree
    ds = voc.kids(tok, T)
    def sub(i, b=bound):
        return build(kids[i], ds[i][0], voc, scope, b)
    if tok[:2] == 'IN': return ['var', scope[int(tok[2:])][0]]
    if tok[0] == 'B' and tok[1:].isdigit(): return ['var', bound[int(tok[1:])][0]]
    if tok.startswith('N:'):
        v = json.loads(tok[2:])
        return ['lit', v if math.isfinite(v) else {'$num': 'Infinity' if v > 0 else '-Infinity'}]
    if tok.startswith('S:'): return ['lit', tok[2:]]
    if tok == 'LT': return ['lit', True]
    if tok == 'LF': return ['lit', False]
    if tok in BIN_NUM or tok in UNARY_NUM or tok in ('slen', 'sindex', 'not', 'and', 'or', 'if', 'cat', 'slice', 'sat', 'lcat', 'lget'):
        return [tok] + [sub(i) for i in range(len(kids))]
    if tok in CMP: return [tok.split(':')[0]] + [sub(i) for i in range(2)]
    if tok.startswith('llen:'): return ['llen', sub(0)]
    if tok.startswith('LIST'): return ['list', elem(T)] + [sub(i) for i in range(len(kids))]
    if tok == 'NULLV': return ['nullv']
    if tok == 'THROW': return ['throw']
    if tok in ('oget', 'ohas', 'okeys', 'olen'): return [tok] + [sub(i) for i in range(len(kids))]
    if tok == 'ABSV': return ['absv']
    if tok in PRIMS: return ['prim', PRIMS[tok][2]] + [sub(i) for i in range(len(kids))]
    if tok.startswith('typeis:'): return ['typeis', tok[7:], sub(0)]
    if tok in ('tonum', 'tonumU'): return ['tonum', sub(0)]
    if tok in ('tostr', 'tostrb', 'tostrU'): return ['tostr', sub(0)]
    if tok in ('mnew', 'snew'): return [tok]
    if tok in MSOP: return [MSOP[tok]] + [sub(i) for i in range(len(kids))]
    if tok.startswith('SELF#'): return ['self'] + [sub(i) for i in range(len(kids))]
    if tok.startswith('up:'): return ['up', sub(0)]
    if tok.startswith('case:'):
        _uid[0] += 1; u = _uid[0]; ms = UMEM[tok[5:]]; brs = []
        for i, m in enumerate(ms):
            nm = 'q%dc%d' % (u, i); brs.append([m, nm, sub(i + 1, [(nm, m)] + bound)])
        return ['case', sub(0), brs]
    if tok.startswith('REC:'): return ['rec', [[f, sub(i)] for i, (f, _) in enumerate(fields(tok[4:]))]]
    if tok.startswith('get:'): return ['get', sub(0), tok[4:].rsplit('.', 1)[1]]
    _uid[0] += 1; u = _uid[0]
    if tok == 'filter':
        nm = 'q%d' % u; return ['filter', sub(0), nm, sub(1, [(nm, elem(T))] + bound)]
    if tok.startswith('map:'):
        a = tok[4:]; nm = 'q%d' % u; return ['map', sub(0), nm, sub(1, [(nm, a)] + bound)]
    if tok in ('foldc', 'foldn'):
        n1, n2 = 'q%da' % u, 'q%de' % u; return [tok, sub(0), sub(1), n1, n2, sub(2, [(n2, 'str' if tok == 'foldc' else 'num'), (n1, T)] + bound)]
    if is_find(tok):
        a = tok.split(':', 1)[1]; nm = 'q%d' % u; op = tok.split(':')[0]
        r = [op, sub(0), nm, sub(1, [(nm, a)] + bound)]
        return r + ([sub(2)] if op == 'find' else [])
    if tok in ('somec', 'everyc', 'findic', 'somen', 'everyn', 'findin'):
        nm = 'q%d' % u; return [tok, sub(0), nm, sub(1, [(nm, 'str' if tok.endswith('c') else 'num')] + bound)]
    if tok.startswith('fold:'):
        a = tok[5:]; n1, n2 = 'q%da' % u, 'q%de' % u
        return ['fold', sub(0), sub(1), n1, n2, sub(2, [(n2, a), (n1, T)] + bound)]
    raise Exception(tok)

def show(tree):
    tok, kids = tree
    return tok if not kids else tok + '(' + ','.join(show(k) for k in kids) + ')'

# ---------------------------------------------------------------- spec encoder
HB = 768
def toks_of(s):
    return re.findall(r"[A-Za-z_]+|-?\d+(?:\.\d+)?|[^\sA-Za-z0-9]", s)

def num_col(xs):
    out = []
    for x in xs:
        out.append(x)
    return out

def feq(a, b):
    if isinstance(a, float) and isinstance(b, float):
        if math.isnan(a) and math.isnan(b): return True
        return a == b
    if isinstance(a, bool) != isinstance(b, bool): return False
    try: return a == b
    except Exception: return False

def derived(vals, ty):
    """list of (columns) derived from an input column of type ty: each a list (same length) or None"""
    cols = []
    def mk(f):
        r = []
        for v in vals:
            try: r.append(f(v))
            except Exception: r.append(None)
        return r
    if ty == 'num':
        fl = lambda v: float(math.floor(v)) if math.isfinite(v) else v
        cols = [mk(lambda v: v), mk(lambda v: -v), mk(fl), mk(lambda v: v + 1), mk(lambda v: v - 1), mk(lambda v: v * 2), mk(lambda v: v / 2), mk(lambda v: v * v), mk(lambda v: abs(v))]
    elif ty == 'str':
        cols = [mk(lambda v: v), mk(lambda v: float(len(v))), mk(lambda v: v[:1]), mk(lambda v: v[1:]), mk(lambda v: v + v), mk(lambda v: v[::-1])]
    elif ty == 'bool':
        cols = [mk(lambda v: v), mk(lambda v: not v)]
    elif ty.startswith('L<'):
        cols = [mk(lambda v: v), mk(lambda v: float(len(v))), mk(lambda v: v[::-1]), mk(lambda v: v[1:]), mk(lambda v: v[:-1]), mk(lambda v: v[:1]), mk(lambda v: v[-1:]),
                mk(lambda v: float(sum(v))), mk(lambda v: float(max(v))), mk(lambda v: float(min(v))), mk(lambda v: sorted(v)), mk(lambda v: v + v)]
    elif ty.startswith('U<'):
        tg = lambda v: vtag(v)
        cols = [mk(lambda v: v)] + [mk(lambda v, g=g: tg(v) == g) for g in TAGS] + [mk(lambda v: v if isinstance(v, float) and not isinstance(v, bool) else None), mk(lambda v: v if isinstance(v, str) else None),
                mk(lambda v: float(len(v)) if isinstance(v, (str, list)) else None), mk(lambda v: v if isinstance(v, list) else None)]
    elif ty.startswith('R{'):
        for f, _ in fields(ty): cols.append(mk(lambda v, f=f: v[f]))
    return cols
NDER = {'num': 9, 'str': 6, 'bool': 2}
NDL = 12

def col_match(out, col):
    n = 0; k = 0
    for o, c in zip(out, col):
        if c is None: continue
        k += 1
        if feq(o, c): n += 1
    return (n / len(out)) if k else 0.0

def vtag(v):
    if v is NULLO: return 'null'
    if v is ABSO: return 'absent'
    if isinstance(v, bool): return 'bool'
    if isinstance(v, (int, float)): return 'num'
    if isinstance(v, str): return 'str'
    if isinstance(v, list): return 'list'
    if isinstance(v, dict):
        for k, ks in OPKEY.items():
            if any(x in v for x in ks): return k
    return 'rec'

def encode_spec(voc, scope, outT, stm, rows, nslot_feat=4):
    """scope [(name,type obj)], outT type obj, stm list of text, rows list of (ins(list of decoded), out decoded) visible"""
    NT = voc.NT; parts = []
    sk = [tk(t) for _, t in scope]; ok = tk(outT)
    sig = np.zeros((6 + 1) * (NT + 1), np.float32)
    for i in range(6):
        sig[i * (NT + 1) + (voc.tid[sk[i]] if i < len(sk) else NT)] = 1
    sig[6 * (NT + 1) + voc.tid[ok]] = 1
    hv = np.zeros(HB, np.float32)
    for s in stm:
        t = toks_of(s)
        for i, w in enumerate(t):
            hv[zlib.crc32(w.encode()) % HB] += 1
            if i + 1 < len(t): hv[zlib.crc32((w + ' ' + t[i + 1]).encode()) % HB] += 1
    hv = np.log1p(hv)
    # rows
    outs = [r[1] for r in rows]; n = max(len(rows), 1)
    f = []
    # output stats
    if ok == 'num':
        fin = [o for o in outs if isinstance(o, float) or isinstance(o, int)]
        f += [np.mean([o == 0 for o in fin]) if fin else 0, np.mean([o == 1 for o in fin]) if fin else 0, np.mean([isinstance(o, float) and math.isnan(o) for o in fin]) if fin else 0,
              np.mean([isinstance(o, float) and math.isinf(o) for o in fin]) if fin else 0, np.mean([o < 0 for o in fin if o == o]) if fin else 0,
              np.mean([float(o).is_integer() for o in fin if o == o and math.isfinite(o)] or [0])]
    else: f += [0] * 6
    f += [len(set(json.dumps(o, default=str) for o in outs)) / n, 1.0 if len(set(json.dumps(o, default=str) for o in outs)) == 1 else 0.0]
    if ok.startswith('L<') or ok == 'str':
        ls = [len(o) for o in outs]; f += [np.mean(ls) / 5, np.mean([l == 0 for l in ls]), (np.std(ls) == 0) * 1.0, min(ls) / 5]
    else: f += [0] * 4
    if ok == 'bool': f += [np.mean([bool(o) for o in outs])]
    else: f += [0]
    # relation features: out vs derived columns of each slot (and pairs)
    rel = np.zeros(nslot_feat * 14, np.float32)
    lenrel = np.zeros(nslot_feat * 3, np.float32)
    dcols = []
    for k in range(min(len(scope), nslot_feat)):
        col = [r[0][k] for r in rows]; st = sk[k]
        try: ds = derived(col, st)
        except Exception: ds = []
        dcols.append((st, ds))
        for j, dc in enumerate(ds[:14]):
            # only meaningful if the derived column has the output's kind
            rel[k * 14 + j] = col_match(outs, dc)
        # length relation of out vs input for list/str
        if (ok.startswith('L<') or ok == 'str') and (st.startswith('L<') or st == 'str'):
            try:
                lo = [len(o) for o in outs]; li = [len(c) for c in col]
                lenrel[k * 3] = np.mean([a == b for a, b in zip(lo, li)]); lenrel[k * 3 + 1] = np.mean([a == b + 1 for a, b in zip(lo, li)]); lenrel[k * 3 + 2] = np.mean([a < b for a, b in zip(lo, li)])
            except Exception: pass
    pr = np.zeros(6 * 4, np.float32); pi = 0
    nums = [k for k in range(min(len(scope), nslot_feat)) if sk[k] == 'num']
    for a in range(len(nums)):
        for b in range(a + 1, len(nums)):
            if pi >= 6: break
            x = [r[0][nums[a]] for r in rows]; y = [r[0][nums[b]] for r in rows]
            for j, fn in enumerate([lambda p, q: p + q, lambda p, q: p - q, lambda p, q: p * q, lambda p, q: p / q if q != 0 else None]):
                try: pr[pi * 4 + j] = col_match(outs, [fn(p, q) for p, q in zip(x, y)])
                except Exception: pass
            pi += 1
    strs = [k for k in range(min(len(scope), nslot_feat)) if sk[k] == 'str']
    cs = np.zeros(2, np.float32)
    if len(strs) >= 2:
        x = [r[0][strs[0]] for r in rows]; y = [r[0][strs[1]] for r in rows]
        cs[0] = col_match(outs, [p + q for p, q in zip(x, y)]); cs[1] = col_match(outs, [q + p for p, q in zip(x, y)])
    lc = np.zeros(1, np.float32)
    ls_ = [k for k in range(min(len(scope), nslot_feat)) if sk[k].startswith('L<')]
    if len(ls_) >= 2:
        x = [r[0][ls_[0]] for r in rows]; y = [r[0][ls_[1]] for r in rows]
        lc[0] = col_match(outs, [p + q for p, q in zip(x, y)])
    nrows = np.array([min(len(rows), 16) / 16.0, len(stm) / 20.0], np.float32)
    # M17: per-shape groups (type-test / case idea): for the first 2 inputs, per shape: share of rows, output constant inside the group, output equals the input inside the group
    NG = len(TAGS); grp = np.zeros(2 * NG * 3 + NG, np.float32)
    for k in range(min(len(scope), 2)):
        col = [r[0][k] for r in rows]
        for gi, g in enumerate(TAGS):
            ix = [i for i, v in enumerate(col) if vtag(v) == g]
            if not ix: continue
            grp[(k * NG + gi) * 3] = len(ix) / n
            os_ = set(json.dumps(outs[i], default=str) for i in ix)
            grp[(k * NG + gi) * 3 + 1] = 1.0 if len(os_) == 1 else 0.0
            grp[(k * NG + gi) * 3 + 2] = 1.0 if all(feq(outs[i], col[i]) for i in ix) else 0.0
    for o in outs: grp[2 * NG * 3 + TAGS.index(vtag(o))] += 1.0 / n if vtag(o) in TAGS else 0
    return np.nan_to_num(np.concatenate([sig, hv, np.array(f, np.float32), rel, lenrel, pr, cs, lc, nrows, grp]).astype(np.float32), nan=0.0, posinf=1.0, neginf=-1.0)

def collect_types(path_list, limit=None):
    """register all types seen in scope/out/subexpressions; return rec keys and elem keys"""
    n = 0
    for p in path_list:
        for line in open(p, encoding='utf8'):
            r = json.loads(line)
            for _, t in r['scope']: reg(t)
            reg(r['out'])
            n += 1
            if limit and n >= limit: break
    recs = sorted(k for k in TOBJ if k.startswith('R{'))
    elems = sorted(set(elem(k) for k in TOBJ if k.startswith('L<')))
    return recs, elems
