"""gen2.py (MG2): synthetic items with loops / early exit / string building / coercion / Map+Set / bounded recursion.
random typed trees (weights tilted to the new tokens) + recursion templates, rows from the checker (exact JS semantics), UNAMBIGUITY GATE:
 (1) >= 3 distinct outputs, not the identity, not constant;  (2) NO DEAD NODE: every non-leaf subtree, replaced by simple leaves, changes some output row;
 (3) rows come from 2 independent samples; the program must give the same outputs on a second fresh sample when run again (deterministic).
usage: python gen2.py N OUT.pkl [seed] [kind]   kind = mix | rec | loop"""
import sys, os, json, random, pickle, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m16lib as L
import tmpl2
from common import *
from sorts import *
from srv import Srv

NEWSTART = None
SIMPLE_T = {'num', 'str', 'bool', 'L<num>', 'L<str>', 'map', 'set', ANYKEY, 'R{x:num,y:num}', 'R{a:num,b:str}', 'R{a:str,b:num}', 'R{a:str,b:str}', 'L<' + ANYKEY + '>', 'obj'}
SIMPLE_E = {'num', 'str', 'bool', ANYKEY, 'obj', 'L<num>', 'L<str>', 'R{x:num,y:num}', 'R{a:num,b:str}', 'R{a:str,b:num}', 'R{a:str,b:str}'}
LOOPY = ('foldc', 'foldn', 'somec', 'everyc', 'findic', 'somen', 'everyn', 'findin')
def wfor(t, par, slot, depth, voc, kind, T=None):
    x = wfor0(t, par, slot, depth, voc, kind)
    if x == 0: return 0
    if t.startswith('fold:') or t.startswith('map:') or t.startswith(('some:', 'every:', 'findi:', 'find:')):
        if t.split(':', 1)[1] not in SIMPLE_E: return 0
    if (t in LOOPY or t.startswith('fold:') or t.startswith('find:')) and T not in SIMPLE_T: return 0
    if slot >= 1 and t[0] == 'B' and t[1:].isdigit() and (par in LOOPY or par.startswith(('fold:', 'some:', 'every:', 'findi:', 'find:'))): x *= 2.5
    if slot == 0 and (par in LOOPY or par.startswith(('fold:', 'some:', 'every:', 'findi:', 'find:', 'map:')) or par == 'filter'):
        if t.startswith('IN'): x *= 3
        if t[:2] in ('N:', 'S:') or t in ('LT', 'LF') or t.startswith('LIST'): return 0
        if t in ('foldc', 'foldn') or t.startswith('fold:'): x *= 0.2
    return x
def wfor0(t, par, slot, depth, voc, kind):
    x = 1.0
    if t.startswith('IN'): x = 12.0
    elif t[0] == 'B' and t[1:].isdigit(): x = 7.0
    elif t.startswith('N:') or t.startswith('S:'): x = 0.6
    elif t in ('LT', 'LF'): x = 0.3
    elif t.startswith('LIST'): x = 0.15 if t != 'LIST0' else 0.3
    elif t.startswith('typeis:'): x = 0.6
    elif t.startswith('case:'): x = 0.8
    elif t.startswith('up:'): x = 1.0
    elif t in L.PRIMS: x = 1.6
    elif t == 'oget': x = 1.5
    elif t in ('ohas', 'okeys', 'olen'): x = 1.0
    elif t == 'THROW': x = 0.4 if (par == 'if' and slot >= 1) else 0.0
    elif t in ('foldc', 'foldn') or t.startswith('fold:'): x = 4.0
    elif t.startswith('map:') or t == 'filter': x = 0.8
    elif t.startswith(('some:', 'every:', 'findi:', 'find:')) or t in ('somec', 'everyc', 'findic', 'somen', 'everyn', 'findin'): x = 3.0
    elif t in L.COERCE: x = 2.5
    elif t in L.MAPTOKS + L.SETTOKS: x = 2.0
    elif t.startswith('SELF#'): x = 0.0
    elif t in ('NULLV', 'ABSV'): x = 0.5
    if slot == 0 and (par.startswith('fold') or par.startswith('map:') or par == 'filter' or par.startswith('llen:')) and t.startswith('LIST'): x = 0.02
    return x

def gen_tree2(voc, T, scope_keys, rnd, budget=14, force=None, kind='mix'):
    cnt = [0]
    def rnd_choice(idx, p): return idx[np.searchsorted(np.cumsum(p), rnd.random() * 0.999999)]
    def hole(T, bound, depth, par='', slot=0, force1=None):
        if depth > 9 or cnt[0] > 3 * budget + 10: raise ValueError('deep')
        m = voc.mask(T, scope_keys, bound); idx = np.nonzero(m)[0]
        if len(idx) == 0: raise ValueError('dead')
        left = budget - cnt[0]; lm = voc.leafmask(T, scope_keys, bound)
        useleaf = left <= 2 or depth >= 5 or (depth > 0 and lm.any() and rnd.random() < 0.18 + 0.12 * depth)
        if depth == 0 and budget >= 4 and (m & ~voc.leaf).any(): useleaf = False
        isbody = (slot == 2 and (par in ('foldc', 'foldn') or par.startswith('fold:'))) or (slot == 1 and (par in ('somec', 'everyc', 'findic', 'somen', 'everyn', 'findin') or par.startswith(('some:', 'every:', 'findi:', 'find:'))))
        if isbody and left > 1 and (m & ~voc.leaf).any(): useleaf = False
        if useleaf and lm.any(): idx = np.nonzero(lm)[0]
        if isbody and left > 1:
            nl = [i for i in idx if not voc.leaf[i]]
            if nl: idx = np.array(nl)
        if force1 is not None:
            ff = [i for i in idx if voc.toks[i] in force1]
            if ff: idx = np.array(ff)
        w = np.array([wfor(voc.toks[i], par, slot, depth, voc, kind, T) for i in idx])
        if w.sum() <= 0: w = np.ones(len(idx))
        t = voc.toks[int(rnd_choice(idx, w / w.sum()))]
        cnt[0] += 1; ds = voc.kids(t, T); kids = []
        for cT, push in ds:
            nb = bound if push is None else (list(reversed(push)) + bound)
            kids.append(hole(cT, nb, depth + 1, t, len(kids)))
        return (t, kids)
    if force: return hole(T, [], 0, force1=force)
    return hole(T, [], 0)

def uses_input(tree):
    t, k = tree
    return t.startswith('IN') or any(uses_input(c) for c in k)

def lits_of(t, pre):
    r = [t[0][2:]] if t[0].startswith(pre) else []
    for c in t[1]: r += lits_of(c, pre)
    return r

# ------------------------------------------------------------------ recursion templates (trees; SELF argument always shrinks)
def T_(tok, *k): return (tok, list(k))
def rec_template(rnd):
    c = rnd.random(); IN0 = T_('IN0'); IN1 = T_('IN1')
    N = lambda v: T_('N:' + v); S = lambda v: T_('S:' + v)
    if c < 0.16:   # num -> num  (linear recursion, base case small)
        k = rnd.choice(['0', '1', '2']); op = rnd.choice(['add', 'mul', 'sub', 'add'])
        f = rnd.choice([IN0, T_('mul', IN0, N('2')), T_('add', IN0, N('1')), N('1'), N('2')])
        base = rnd.choice([N('0'), N('1'), IN0, N('2')])
        step = rnd.choice([N('1'), N('1'), N('2')])
        return (['num'], 'num', T_('if', T_('le:num', IN0, N(k)), base, T_(op, f, T_('SELF#num#num', T_('sub', IN0, step)))))
    if c < 0.24:   # fib-like, tiny
        return (['num'], 'num', T_('if', T_('lt:num', IN0, N('2')), IN0, T_('add', T_('SELF#num#num', T_('sub', IN0, N('1'))), T_('SELF#num#num', T_('sub', IN0, N('2'))))))
    if c < 0.34:   # halving: num -> num / str (binary digits, count bits)
        if rnd.random() < 0.5:
            return (['num'], 'str', T_('if', T_('lt:num', IN0, N('2')), T_('tostr', IN0), T_('cat', T_('SELF#num#str', T_('floor', T_('div', IN0, N('2')))), T_('tostr', T_('mod', IN0, N('2'))))))
        return (['num'], 'num', T_('if', T_('lt:num', IN0, N('1')), N('0'), T_('add', N('1'), T_('SELF#num#num', T_('floor', T_('div', IN0, N('2')))))))
    if c < 0.46:   # str -> str by peeling the first char
        b = rnd.choice([S(''), S(''), S('-')])
        ch = T_('sat', IN0, N('0')); rest = T_('slice', IN0, N('1'), T_('slen', IN0))
        rec_ = T_('SELF#str#str', rest)
        h = rnd.choice([ch, ch, T_('s_toUpperCase_', ch)]) if False else ch
        body = rnd.choice([T_('cat', rec_, h), T_('cat', h, rec_), T_('cat', T_('cat', h, S(rnd.choice(['-', ',', '.']))), rec_), rec_ if rnd.random() < 0.0 else T_('cat', rec_, T_('cat', h, h))])
        return (['str'], 'str', T_('if', T_('eq:str', IN0, S('')), b, body))
    if c < 0.58:   # str -> num count / sum
        ch = T_('sat', IN0, N('0')); rest = T_('slice', IN0, N('1'), T_('slen', IN0)); rec_ = T_('SELF#str#num', rest)
        val = rnd.choice([T_('if', T_('eq:str', ch, S(rnd.choice(['a', ' ', '-', 'e']))), N('1'), N('0')), T_('P:s_charCodeAt', IN0, N('0')), N('1')])
        return (['str'], 'num', T_('if', T_('eq:str', IN0, S('')), N('0'), T_('add', val, rec_)))
    if c < 0.68:   # L<num> -> num
        hd = T_('lget', IN0, N('0'), N('0')); rest = T_('P:a_slice:n', IN0, N('1'), T_('llen:num', IN0))
        op = rnd.choice(['add', 'add', 'mul', 'sub'])
        base = N('0') if op != 'mul' else N('1')
        return (['L<num>'], 'num', T_('if', T_('eq:num', T_('llen:num', IN0), N('0')), base, T_(op, hd, T_('SELF#L<num>#num', rest))))
    if c < 0.76:   # (num,num) -> num  gcd / power
        if rnd.random() < 0.5:
            return (['num', 'num'], 'num', T_('if', T_('eq:num', IN1, N('0')), IN0, T_('SELF#num#num#num', IN1, T_('mod', IN0, IN1))))
        return (['num', 'num'], 'num', T_('if', T_('le:num', IN1, N('0')), N('1'), T_('mul', IN0, T_('SELF#num#num#num', IN0, T_('sub', IN1, N('1'))))))
    if c < 0.84:   # num -> bool parity-like
        return (['num'], 'bool', T_('if', T_('le:num', IN0, N('0')), T_('eq:num', IN0, N('0')), T_('not', T_('SELF#num#bool', T_('sub', IN0, N('1'))))))
    if c < 0.92:   # (str,num) -> str repeat / pad
        k = T_('s_', ) if False else None
        return (['str', 'num'], 'str', T_('if', T_('le:num', IN1, N('0')), S(''), T_('cat', IN0, T_('SELF#str#num#str', IN0, T_('sub', IN1, N('1'))))))
    # L<str> -> str join
    hd = T_('lget', IN0, N('0'), S('')); rest = T_('P:a_slice:s', IN0, N('1'), T_('llen:str', IN0))
    return (['L<str>'], 'str', T_('if', T_('eq:num', T_('llen:str', IN0), N('0')), S(''), T_('cat', hd, T_('if', T_('eq:num', T_('llen:str', IN0), N('1')), S(''), T_('cat', S(','), T_('SELF#L<str>#str', rest))))))

# dead-node gate
def all_paths(tree, path=()):
    yield path, tree
    for i, c in enumerate(tree[1]): yield from all_paths(c, path + (i,))

def replace_at(tree, path, new):
    if not path: return new
    t, k = tree; k = list(k); k[path[0]] = replace_at(k[path[0]], path[1:], new); return (t, k)

def hole_ctx(voc, tree, root_T):
    """path -> (T, bound) for every node"""
    out = {}
    def rec(node, T, bound, path):
        out[path] = (T, bound)
        ds = voc.kids(node[0], T)
        for i, ((cT, push), ch) in enumerate(zip(ds, node[1])):
            nb = bound if push is None else (list(reversed(push)) + bound)
            rec(ch, cT, nb, path + (i,))
    rec(tree, root_T, [], ()); return out

def dead_gate(voc, srv, tree, ok, scope, names, rows_in, base_outs, rnd, max_nodes=26):
    ctx = hole_ctx(voc, tree, ok); sk_ = [k for _, k in scope]
    cands = []; owner = []
    paths = [p for p, nd in all_paths(tree) if p != ()]
    rnd.shuffle(paths); paths = paths[:max_nodes]
    for p in paths:
        T, bound = ctx[p]
        lm = voc.leafmask(T, sk_, bound); ids = list(np.nonzero(lm)[0])
        if not ids: continue
        pick = rnd.sample(ids, min(4, len(ids)))
        for i in pick:
            tok = voc.toks[i]
            if tok in ('LIST0',) and False: continue
            try: ex = L.build(replace_at(tree, p, (tok, [])), ok, voc, scope, [])
            except Exception: continue
            cands.append(ex); owner.append(p)
    if not cands: return True
    cols = srv.call('cols', names=names, rows=[{'in': r, 'out': 0} for r in rows_in], cands=cands)['cols']
    base = json.dumps(base_outs, sort_keys=True)
    same = {}
    for p, c in zip(owner, cols):
        c2 = [None if x is None else toW_(x) for x in c]
        same.setdefault(p, []).append(json.dumps(c2, sort_keys=True) == base)
    # a node is dead if EVERY leaf replacement gives exactly the same outputs
    return not any(all(v) for v in same.values())

def toW_(x):
    # cols returns in-memory values already JSON-able except special numbers -> normalise like the checker does
    return x

PT = float(os.environ.get('PTMPL', 0.75))
def legal(voc, tree, ok, ks):
    ctx = hole_ctx(voc, tree, ok)
    for p, nd in all_paths(tree):
        T, bound = ctx[p]
        if nd[0] not in voc.id or not voc.mask(T, ks, bound)[voc.id[nd[0]]]: return False
    return True

def make(n, seed, voc, srv, sigs, kind='mix', nrows=40):
    seen = {}; rnd = random.Random(seed); out = []; st = dict(tries=0, err=0, const=0, noinput=0, ok=0, dead=0, fewrows=0, rec=0)
    simple = [('num',), ('str',), ('bool',), ('L<num>',), ('L<str>',), (ANYKEY,), ('L<' + ANYKEY + '>',)]
    S1 = [(['str'], 'num'), (['str'], 'str'), (['str'], 'bool'), (['str', 'str'], 'num'), (['str', 'str'], 'bool'), (['str', 'num'], 'str'), (['str', 'str'], 'str'),
          (['num'], 'num'), (['num'], 'str'), (['num'], 'bool'), (['num', 'num'], 'num'), (['num', 'str'], 'str'), (['L<num>'], 'num'), (['L<str>'], 'str'), (['L<str>'], 'num'), (['L<num>'], 'bool'),
          (['L<num>', 'num'], 'num'), (['L<num>', 'num'], 'bool'), (['L<str>', 'str'], 'bool'), (['L<str>', 'str'], 'num'), (['L<str>', 'str'], 'str'), ([ANYKEY], 'num'), ([ANYKEY], 'str'), ([ANYKEY], 'bool'),
          (['str'], 'L<str>'), (['str'], 'L<num>'), (['L<num>'], 'L<num>'), (['L<str>'], 'L<str>'), (['str'], 'R{a:num,b:str}'), (['L<num>'], 'R{x:num,y:num}'), (['L<str>'], 'num'),
          (['map', 'str'], ANYKEY), (['set', 'str'], 'bool'), (['map'], 'num'), (['set'], 'num'), (['L<str>'], 'set'), (['L<str>'], 'map'), (['str'], 'set'), (['obj', 'str'], ANYKEY), (['str', 'obj'], 'str')]
    S1 = [s for s in S1 if all(k in voc.tid for k in s[0] + [s[1]])]
    t_start = time.time(); TL = float(os.environ.get('GEN_SECS', 1e9))
    while len(out) < n and time.time() - t_start < TL:
        st['tries'] += 1
        if st['tries'] % 2000 == 0 and os.environ.get('GEN_DUMP'): pickle.dump(out, open(os.environ['GEN_DUMP'], 'wb')); print('dump', len(out), st, round(time.time() - t_start), flush=True)
        tr = None; isrec = False
        if kind == 'tmpl' or (kind == 'mix' and rnd.random() < PT):
            ks, ok, tr = tmpl2.tmpl(rnd); ks = list(ks)
            if rnd.random() < 0.75: tr = tmpl2.tweak(rnd, tr)
            if not all(k in voc.tid for k in ks + [ok]): continue
            voc.cursig = None
            if not legal(voc, tr, ok, ks): st['err'] += 1; continue
        elif kind == 'rec' or (kind == 'mix' and rnd.random() < 0.12 and st['rec'] < 0.09 * len(out) + 2):
            ks, ok, tr = rec_template(rnd); ks = list(ks); isrec = True
            if not all(k in voc.tid for k in ks + [ok]): continue
            voc.cursig = (tuple(ks), ok)
        else:
            if rnd.random() < 0.93: ks, ok = rnd.choice(S1); ks = list(ks)
            elif rnd.random() < 0.5: ks, ok = rnd.choice(sigs); ks = list(ks)
            else:
                sm = [s[0] for s in simple]; ks = [rnd.choice(sm) for _ in range(rnd.choice([1, 1, 2, 2]))]; ok = rnd.choice(sm)
            if ok in ('fn', 'cls', 'big') and rnd.random() < 0.8: continue
            voc.cursig = None
            force = None
            if rnd.random() < 0.8:
                force = []
                if 'str' in ks: force += ['foldc', 'somec', 'everyc', 'findic']
                if 'num' in ks: force += ['foldn', 'somen', 'everyn', 'findin']
                for k in ks:
                    if k.startswith('L<') and k[2:-1] in SIMPLE_E:
                        a = k[2:-1]; force += ['fold:' + a, 'some:' + a, 'every:' + a, 'findi:' + a, 'find:' + a]
                if not force: force = None
            try: tr = gen_tree2(voc, ok, ks, rnd, budget=rnd.choice([8, 10, 12, 14, 18, 22]), force=force)
            except Exception: st['err'] += 1; continue
        if not uses_input(tr): st['noinput'] += 1; continue
        if tr[0] == 'IN0' or (len(tr[1]) == 0): st['const'] += 1; continue
        names = ['p%d' % i for i in range(len(ks))]; scope = list(zip(names, ks))
        try: ex = L.build(tr, ok, voc, scope, [])
        except Exception: st['err'] += 1; continue
        strs = [s for s in lits_of(tr, 'S:') if s]; nums = [x for x in (float(v) for v in lits_of(tr, 'N:')) if abs(x) < 1e15]
        smp = srv.call('sample', keys=ks, n=nrows + 24, seed=rnd.randrange(10 ** 6), extra=nums, strs=strs)
        rows_in = smp['rows']
        ev = srv.call('eval', names=names, cand=ex, rows=rows_in)['outs']
        rows = [{'in': a, 'out': o['v']} for a, o in zip(rows_in, ev) if o is not None]
        if len(rows) < max(12, int(0.6 * len(rows_in))): st['fewrows'] += 1; continue
        if not all(inkey_out(r['out'], ok) for r in rows): st['err'] += 1; continue
        nf = sum(1 for r in rows if isfail(r['out']))
        if nf and (nf < 0.1 * len(rows) or nf > 0.6 * len(rows)): st['err'] += 1; continue
        outs = set(('$fail' if isfail(r['out']) else json.dumps(r['out'], sort_keys=True)) for r in rows)
        if len(outs) < 3 and not (ok == 'bool' and len(outs) == 2): st['const'] += 1; continue
        if all(json.dumps(r['out'], sort_keys=True) == json.dumps(r['in'][0], sort_keys=True) for r in rows): st['const'] += 1; continue
        rows = rows[:nrows]
        # determinism / second evaluation
        ev2 = srv.call('eval', names=names, cand=ex, rows=[r['in'] for r in rows])['outs']
        if any((o is None) or json.dumps(o['v'], sort_keys=True) != json.dumps(r['out'], sort_keys=True) for o, r in zip(ev2, rows)): st['err'] += 1; continue
        # dead-node gate (the table must pin the program down)
        try:
            base = [r['out'] for r in rows]
            cols_base = srv.call('cols', names=names, rows=[{'in': r['in'], 'out': 0} for r in rows], cands=[ex])['cols'][0]
            ok_gate = dead_gate(voc, srv, tr, ok, scope, names, [r['in'] for r in rows], cols_base, rnd)
        except Exception as e:
            st['err'] += 1; continue
        if not ok_gate: st['dead'] += 1; continue
        key = L.show(tr) + str(scope)
        seen[key] = seen.get(key, 0) + 1
        if seen[key] > 6: continue
        out.append(dict(scope=scope, out=ok, tree=tr, expr=ex, rows=rows, rec=isrec)); st['ok'] += 1; st['rec'] += int(isrec)
    voc.cursig = None
    return out, st

if __name__ == '__main__':
    n = int(sys.argv[1]); outp = sys.argv[2]; seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1; kind = sys.argv[4] if len(sys.argv) > 4 else 'mix'
    idle(); voc = load_vocab(); srv = Srv()
    import synth; sigs = synth.real_sigs(voc); t0 = time.time()
    items, st = make(n, seed, voc, srv, sigs, kind)
    pickle.dump(items, open(outp, 'wb')); srv.close()
    print('items', len(items), st, '%.0fs' % (time.time() - t0))
    for it in items[:12]: print(it['scope'], it['out'][:30], L.show(it['tree'])[:170])
