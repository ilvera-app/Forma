"""SYNTHETIC TYPESCRIPT FUNCTIONS in many styles.  Truth is NOT taken from here: the real lifter (the teacher) lifts each source text.
The generator also builds its own expected object, only to check that the generator and the lifter agree."""
import random, math, json, sys
WORDS = ['count','total','index','value','offset','year','month','day','hours','minutes','seconds','width','height','size','limit','delta','ratio','score',
         'step','base','scale','factor','left','right','start','end','min','max','rate','flag','valid','enabled','ready','odd','even','big','small','ok']
FN = ['compute','calc','adjust','clamp','check','isValid','normalize','scaleBy','shift','pick','select','weight','area','span','quarter','bucket']
CONSTS = [0,1,2,3,4,5,6,7,8,9,10,12,16,24,30,31,60,64,100,128,255,256,360,365,400,1000,1024,3600,86400,1000000]

def lit_value(r):
    x = r.random()
    if x < 0.55: return float(r.choice(CONSTS[:12]))
    if x < 0.75: return float(r.choice(CONSTS))
    if x < 0.88: return float(r.randint(0, 99999))
    if x < 0.96: return round(r.random() * 100, r.randint(1, 3))
    return float(r.randint(0, 9)) / 10.0

def fmt_lit(v, r):
    if v == int(v) and abs(v) < 1e15:
        n = int(v); y = r.random()
        if y < 0.80: return str(n)
        if y < 0.88 and n >= 0: return hex(n)
        if y < 0.94 and n >= 1000: return '{:,}'.format(n).replace(',', '_')
        if y < 0.97 and n % 1000 == 0 and n > 0: return '%de3' % (n // 1000)
        return str(n) + '.0' if r.random() < 0.5 else str(n)
    s = repr(v)
    if r.random() < 0.15 and s.startswith('0.'): s = s[1:]
    return s

class G:
    def __init__(self, r, ptypes, profile):
        self.r = r; self.ptypes = ptypes; self.profile = profile
    def leaf(self, t):
        r = self.r
        cands = [i for i, p in enumerate(self.ptypes) if p == t]
        if t == 'n':
            if cands and r.random() < 0.6: return ('param', r.choice(cands))
            if r.random() < 0.02: return ('special', 'NaN' if r.random() < 0.5 else 'Infinity')
            return ('num', lit_value(r))
        if cands and r.random() < 0.8: return ('param', r.choice(cands))
        return ('bool', r.random() < 0.5)
    def gen(self, t, d):
        r = self.r
        if d <= 0 or r.random() < 0.12 + (0.0 if d > 1 else 0.25): return self.leaf(t)
        x = r.random()
        if t == 'n':
            if x < 0.07: return ('neg', self.gen('n', d - 1))
            if x < 0.80: return ('bin', r.choice('+-*/%' if r.random() < 0.8 else '+-*'), self.gen('n', d - 1), self.gen('n', d - 1))
            return ('tern', self.gen('b', d - 1), self.gen('n', d - 1), self.gen('n', d - 1))
        if x < 0.08: return ('not', self.gen('b', d - 1))
        if x < 0.50: return ('cmp', r.choice(['<', '<=', '>', '>=', '===', '!==', '==', '!=']), self.gen('n', d - 1), self.gen('n', d - 1))
        if x < 0.58 and any(p == 'b' for p in self.ptypes): return ('cmp', r.choice(['===', '!==']), self.gen('b', d - 1), self.gen('b', d - 1))
        if x < 0.80: return (r.choice(['and', 'or']), self.gen('b', d - 1), self.gen('b', d - 1))
        return ('tern', self.gen('b', d - 1), self.gen('b', d - 1), self.gen('b', d - 1))

def typ(t):
    k = t[0]
    if k == 'param': return None
    if k in ('num', 'special', 'neg', 'bin'): return 'n'
    if k in ('bool', 'not', 'cmp', 'and', 'or'): return 'b'
    return None

PREC = {'tern': 1, 'or': 2, 'and': 3, 'eq': 4, 'rel': 5, 'add': 6, 'mul': 7, 'unary': 8, 'atom': 9}
def prec(t):
    k = t[0]
    if k == 'tern': return 1
    if k == 'or': return 2
    if k == 'and': return 3
    if k == 'cmp': return 4 if t[1] in ('===', '!==', '==', '!=') else 5
    if k == 'bin': return 6 if t[1] in '+-' else 7
    if k in ('neg', 'not'): return 8
    return 9

def to_obj(t, ptypes, defs):
    k = t[0]
    if k == 'param': return {'k': 'param', 'i': t[1], 't': 'num' if ptypes[t[1]] == 'n' else 'bool'}
    if k == 'num': return {'k': 'num', 'v': t[1], 't': 'num'}
    if k == 'special': return {'k': 'num', 'v': float('nan') if t[1] == 'NaN' else float('inf'), 't': 'num'}
    if k == 'bool': return {'k': 'bool', 'v': t[1], 't': 'bool'}
    if k == 'ref': return to_obj(defs[t[1]], ptypes, defs)
    if k == 'neg': return {'k': 'neg', 'a': to_obj(t[1], ptypes, defs), 't': 'num'}
    if k == 'not': return {'k': 'not', 'a': to_obj(t[1], ptypes, defs), 't': 'bool'}
    if k == 'bin': return {'k': 'bin', 'o': t[1], 'a': to_obj(t[2], ptypes, defs), 'b': to_obj(t[3], ptypes, defs), 't': 'num'}
    if k == 'cmp':
        o = {'==': '===', '!=': '!=='}.get(t[1], t[1])
        return {'k': 'cmp', 'o': o, 'a': to_obj(t[2], ptypes, defs), 'b': to_obj(t[3], ptypes, defs), 't': 'bool'}
    if k == 'and': return {'k': 'ite', 'c': to_obj(t[1], ptypes, defs), 'a': to_obj(t[2], ptypes, defs), 'b': {'k': 'bool', 'v': False, 't': 'bool'}, 't': 'bool'}
    if k == 'or': return {'k': 'ite', 'c': to_obj(t[1], ptypes, defs), 'a': {'k': 'bool', 'v': True, 't': 'bool'}, 'b': to_obj(t[2], ptypes, defs), 't': 'bool'}
    if k == 'tern':
        a = to_obj(t[2], ptypes, defs)
        return {'k': 'ite', 'c': to_obj(t[1], ptypes, defs), 'a': a, 'b': to_obj(t[3], ptypes, defs), 't': a['t']}

class Printer:
    def __init__(self, r, pnames, defs):
        self.r = r; self.pn = pnames; self.defs = defs
    def sp(self): return ' ' if self.r.random() < 0.93 else ''
    def p(self, t, need):
        s = self.raw(t)
        if prec(t) < need or (self.r.random() < 0.06 and prec(t) < 9): return '(' + s + ')'
        return s
    def raw(self, t):
        k = t[0]; sp = self.sp
        if k == 'param': return self.pn[t[1]]
        if k == 'num': return fmt_lit(t[1], self.r)
        if k == 'special': return t[1]
        if k == 'bool': return 'true' if t[1] else 'false'
        if k == 'ref': return t[1]
        if k == 'neg':
            inner = self.p(t[1], 8); return '-' + ('(' + inner + ')' if inner.startswith('-') else inner)
        if k == 'not': return '!' + self.p(t[1], 8)
        if k == 'bin':
            pr = prec(t); return self.p(t[2], pr) + ' ' + t[1] + ' ' + self.p(t[3], pr + 1)
        if k == 'cmp':
            pr = prec(t); return self.p(t[2], pr) + ' ' + t[1] + ' ' + self.p(t[3], pr + 1)
        if k == 'and': return self.p(t[1], 3) + ' && ' + self.p(t[2], 4)
        if k == 'or': return self.p(t[1], 2) + ' || ' + self.p(t[2], 3)
        if k == 'tern': return self.p(t[1], 2) + ' ? ' + self.p(t[2], 2) + ' : ' + self.p(t[3], 1)

def replace_node(t, target, new):
    if t is target: return new
    k = t[0]
    if k in ('neg', 'not'): return (k, replace_node(t[1], target, new))
    if k in ('bin', 'cmp'): return (k, t[1], replace_node(t[2], target, new), replace_node(t[3], target, new))
    if k in ('and', 'or'): return (k, replace_node(t[1], target, new), replace_node(t[2], target, new))
    if k == 'tern': return (k, replace_node(t[1], target, new), replace_node(t[2], target, new), replace_node(t[3], target, new))
    return t
def nodes(t, acc=None):
    acc = [] if acc is None else acc
    acc.append(t); k = t[0]
    if k in ('neg', 'not'): nodes(t[1], acc)
    elif k in ('bin', 'cmp'): nodes(t[2], acc); nodes(t[3], acc)
    elif k in ('and', 'or'): nodes(t[1], acc); nodes(t[2], acc)
    elif k == 'tern': nodes(t[1], acc); nodes(t[2], acc); nodes(t[3], acc)
    return acc
def tsize(t): return len(nodes(t))

PROFILES = {'chain': [(1.0, 1)], 'mix': [(0.35, 1), (0.30, 2), (0.25, 3), (0.10, 4)], 'large': [(0.4, 5), (0.6, 6)], 'any3': [(1.0, 3)]}
def pick_depth(r, profile):
    x = r.random(); c = 0
    for p, d in PROFILES[profile]:
        c += p
        if x <= c: return d
    return PROFILES[profile][-1][1]

def chain_tree(r, ptypes, g):
    """range-check style: a && b && c ..., terms compare a parameter with a number; sometimes an early guard first"""
    num_idx = [i for i, p in enumerate(ptypes) if p == 'n']
    def term():
        i = r.choice(num_idx); op = r.choice(['<', '<=', '>', '>=', '===', '!==', '>=', '<', '<='])
        return ('cmp', op, ('param', i), ('num', float(r.choice(CONSTS[:14]) if r.random() < 0.85 else r.randint(0, 500))))
    def chain(k):
        j = r.choice(['and', 'and', 'and', 'or']); t = term()
        for _ in range(k - 1): t = (j, t, term())
        return t
    t = chain(r.randint(3, 8))
    if r.random() < 0.4: t = ('tern', term(), chain(r.randint(1, 3)), t)
    if r.random() < 0.15: t = ('not', t)
    return t

def make(seed, profile='mix'):
    r = random.Random(seed)
    np_ = r.choice([1, 1, 1, 2, 2, 3, 4])
    ptypes = [r.choice(['n', 'n', 'n', 'b']) if i > 0 or r.random() < 0.15 else 'n' for i in range(np_)]
    rt = 'n' if r.random() < 0.6 else 'b'
    g = G(r, ptypes, profile)
    if profile == 'chain':
        if not any(p == 'n' for p in ptypes): ptypes[0] = 'n'
        g = G(r, ptypes, profile); rt = 'b'; t = chain_tree(r, ptypes, g)
    else:
        t = g.gen(rt, pick_depth(r, profile))
    if t[0] == 'param' and r.random() < 0.9: t = g.gen(rt, 2)
    names = r.sample(WORDS, np_ + 4)
    pnames = names[:np_]; cnames = names[np_:]
    # hoist some subtrees into constants
    defs = {}; order = []
    nh = r.choice([0, 0, 0, 1, 1, 2, 3]) if tsize(t) >= 4 else 0
    for j in range(nh):
        cand = [n for n in nodes(t) if n[0] not in ('param', 'num', 'bool', 'special', 'ref') and typ(n)]
        if not cand: break
        n = r.choice(cand); nm = cnames[j]
        defs[nm] = n; order.append(nm); t = replace_node(t, n, ('ref', nm))
        if r.random() < 0.4:   # a second use
            leaves = [x for x in nodes(t) if x[0] in ('param', 'num', 'bool') and typ(('num',) if False else (('num',) if typ(n) == 'n' and x[0] in ('num',) else x)) == typ(n)]
            same = [x for x in nodes(t) if x[0] in ('num', 'bool') and typ(x) == typ(n)]
            if same: t = replace_node(t, r.choice(same), ('ref', nm))
    pr = Printer(r, pnames, defs)
    def stmts(t, ind):
        if t[0] == 'tern' and r.random() < 0.6:
            c = pr.p(t[1], 1)
            a_t, b_t = t[2], t[3]
            style = r.randint(0, 3)
            if style == 0:
                return ind + 'if (' + c + ') {\n' + stmts(a_t, ind + '  ') + ind + '}\n' + stmts(b_t, ind)
            if style == 1:
                return ind + 'if (' + c + ') {\n' + stmts(a_t, ind + '  ') + ind + '} else {\n' + stmts(b_t, ind + '  ') + ind + '}\n'
            if style == 2 and a_t[0] != 'tern' and b_t[0] != 'tern':
                return ind + 'if (' + c + ') return ' + pr.p(a_t, 1) + ';\n' + ind + 'return ' + pr.p(b_t, 1) + ';\n'
            return ind + 'if (' + c + ') {\n' + stmts(a_t, ind + '  ') + ind + '}\n' + ind + 'return ' + pr.p(b_t, 1) + ';\n'
        return ind + 'return ' + pr.p(t, 1) + ';\n'
    tn = {'n': 'number', 'b': 'boolean'}
    typed = r.random() < 0.6
    ret_annot = typed and r.random() < 0.7
    plist = ', '.join((pnames[i] + ': ' + tn[ptypes[i]]) if typed else pnames[i] for i in range(np_))
    cdefs = ''.join('  const ' + nm + (': ' + tn[typ(defs[nm])] if typed and r.random() < 0.4 else '') + ' = ' + pr.raw(defs[nm]) + ';\n' for nm in order)
    form = r.choice(['arrow_expr', 'arrow_expr', 'arrow_block', 'func', 'func', 'export_func'])
    if form == 'arrow_expr' and not order and 'if' not in stmts(t, '') and r.random() < 1:
        body = pr.p(t, 1) if t[0] != 'tern' else pr.p(t, 1)
        src = '(' + plist + ')' + (': ' + tn[rt] if ret_annot else '') + ' => ' + body
    else:
        form = 'func' if form == 'arrow_expr' else form
        inner = cdefs + stmts(t, '  ')
        if form == 'arrow_block':
            src = '(' + plist + ')' + (': ' + tn[rt] if ret_annot else '') + ' => {\n' + inner + '}'
        else:
            nm = r.choice(FN)
            src = ('export ' if form == 'export_func' else '') + 'function ' + nm + '(' + plist + ')' + (': ' + tn[rt] if ret_annot or not typed else '') + ' {\n' + inner + '}'
    if r.random() < 0.15: src = '// ' + r.choice(WORDS) + ' helper\n' + src
    if r.random() < 0.1: src = src.replace(' {\n  ', ' {\n  // ' + r.choice(WORDS) + '\n  ', 1)
    sig = ['number' if p == 'n' else 'boolean' for p in ptypes]
    exp = to_obj(t, ptypes, defs)
    return {'seed': seed, 'src': src, 'sig': sig, 'ret': 'number' if rt == 'n' else 'boolean', 'expect': exp}

def enc(v):
    if isinstance(v, float) and not math.isfinite(v): return {'$num': 'NaN' if v != v else ('Infinity' if v > 0 else '-Infinity')}
    if isinstance(v, dict): return {k: enc(x) for k, x in v.items()}
    if isinstance(v, list): return [enc(x) for x in v]
    return v

if __name__ == '__main__':
    out, a, b, profile = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), (sys.argv[4] if len(sys.argv) > 4 else 'mix')
    with open(out, 'w') as f:
        for s in range(a, b):
            ex = make(s, profile)
            f.write(json.dumps(enc(ex)) + '\n')
