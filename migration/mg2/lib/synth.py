"""synth.py (W1): random typed programs in the W1 vocabulary + random inputs of their sorts -> synthetic items (scope, out, tree, rows).
usage: python synth.py N OUT.pkl [seed] : signatures copied from real train concepts (types in vocab) and from simple random ones."""
import sys, os, json, random, pickle, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m16lib as L
from common import *
from sorts import *
from srv import Srv

def gen_tree(voc, T, scope_keys, rnd, budget=14, uweight=1.0):
    cnt = [0]
    def hole(T, bound, depth, par='', slot=0):
        if depth > 9 or cnt[0] > 3 * budget + 10: raise ValueError('deep')
        m = voc.mask(T, scope_keys, bound)
        idx = np.nonzero(m)[0]
        if len(idx) == 0: raise ValueError('dead')
        left = budget - cnt[0]
        lm = voc.leafmask(T, scope_keys, bound)
        useleaf = left <= 2 or depth >= 5 or (depth > 0 and lm.any() and rnd.random() < 0.18 + 0.12 * depth)
        if depth == 0 and budget >= 4 and (m & ~voc.leaf).any(): useleaf = False
        if useleaf and lm.any(): idx = np.nonzero(lm)[0]
        w = []
        for i in idx:
            t = voc.toks[i]; x = 1.0
            if t.startswith('IN') or (t[0] == 'B' and t[1:].isdigit()): x = 5.0
            elif t.startswith('N:') or t.startswith('S:'): x = 0.6
            elif t in ('LT', 'LF'): x = 0.3
            elif t.startswith('LIST'): x = 0.15 if t != 'LIST0' else 0.3
            elif t.startswith('typeis:'): x = 1.5 * uweight
            elif t.startswith('case:'): x = 2.5 * uweight
            elif t.startswith('up:'): x = 3.0 * uweight
            elif t in L.PRIMS: x = 1.6
            elif t == 'oget': x = 3.0
            elif t in ('ohas', 'okeys', 'olen'): x = 2.0
            elif t == 'THROW': x = 1.5 if (par == 'if' and slot >= 1) else 0.0
            elif t.startswith('fold:') or t.startswith('map:') or t == 'filter': x = 0.8
            elif t in ('NULLV', 'ABSV'): x = 1.0
            if slot == 0 and (par.startswith('fold:') or par.startswith('map:') or par == 'filter' or par.startswith('llen:')) and t.startswith('LIST'): x = 0.02
            if depth == 0 and i in (voc.id.get('LT'), voc.id.get('LF')): x = 0.1
            w.append(x)
        w = np.array(w); t = voc.toks[int(rnd_choice(idx, w / w.sum()))]
        cnt[0] += 1
        ds = voc.kids(t, T); kids = []
        for cT, push in ds:
            nb = bound if push is None else (list(reversed(push)) + bound)
            kids.append(hole(cT, nb, depth + 1, t, len(kids)))
        return (t, kids)
    def rnd_choice(idx, p): return idx[np.searchsorted(np.cumsum(p), rnd.random() * 0.999999)]
    return hole(T, [], 0)

def uses_input(tree):
    t, k = tree
    return t.startswith('IN') or any(uses_input(c) for c in k)

def real_sigs(voc, limit=20000):
    sigs = []
    for l in open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/w2/data/real0_train.jsonl'), encoding='utf8'):
        d = json.loads(l)
        if d['src'] != 'real' or d['blur'] != 0 or not d['rows'] or len(d['scope']) > 6: continue
        try: ks = [sk(t) for _, t in d['scope']]; ok = sk(d['out'])
        except Unsup: continue
        if all(k in voc.tid for k in ks + [ok]): sigs.append((ks, ok))
        if len(sigs) >= limit: break
    return sigs

def make(n, seed, voc, srv, sigs, nrows=40, tries=40):
    FAILFRAC = float(os.environ.get('FAILFRAC', 0.2)); OBJFRAC = float(os.environ.get('OBJFRAC', 0.25))
    rnd = random.Random(seed); out = []; stats = dict(tries=0, err=0, const=0, noinput=0, ok=0)
    simple = ['num', 'str', 'bool', 'L<num>', 'L<str>', ANYKEY, 'L<' + ANYKEY + '>']
    objsig = [(['obj'], 'bool'), (['obj'], 'num'), (['obj'], 'L<str>'), (['obj', 'str'], 'bool'), (['obj', 'str'], ANYKEY), (['obj', 'str'], 'num'), (['obj', 'str'], 'str'), (['str', 'obj'], ANYKEY), (['obj', 'num'], 'bool'), (['obj'], ANYKEY), (['obj', 'str', ANYKEY], ANYKEY), (['obj', 'obj'], 'bool')]
    while len(out) < n:
        stats['tries'] += 1
        if rnd.random() < OBJFRAC: ks, ok = rnd.choice(objsig); ks = list(ks)
        elif rnd.random() < 0.7: ks, ok = rnd.choice(sigs); ks = list(ks)
        else:
            ks = [rnd.choice(simple) for _ in range(rnd.choice([1, 1, 2, 2, 3]))]; ok = rnd.choice(simple)
        if ok in ('fn', 'cls', 'map', 'set', 'big') and rnd.random() < 0.8: continue
        uw = 1.0 if any(k.startswith('U<') or k.startswith('L<U') for k in ks + [ok]) else 0.2
        try:
            tr = gen_tree(voc, ok, ks, rnd, budget=rnd.choice([6, 8, 10, 12, 14, 18, 22]), uweight=uw)
            if rnd.random() < FAILFRAC:       # W2: failure class: if(test, THROW, e)
                cnd = gen_tree(voc, 'bool', ks, rnd, budget=rnd.choice([3, 5, 7]), uweight=uw)
                if not uses_input(cnd): raise ValueError('cnd')
                tr = ('if', [cnd, ('THROW', []), tr]); wrapped = True
        except Exception: stats['err'] += 1; continue
        if not uses_input(tr): stats['noinput'] += 1; continue
        names = ['p%d' % i for i in range(len(ks))]
        try: ex = L.build(tr, ok, voc, list(zip(names, ks)), [])
        except Exception: stats['err'] += 1; continue
        strs = [t[2:] for t in L.show(tr).replace('(', ' ').replace(')', ' ').replace(',', ' ').split() if False]
        def lits(t):
            r = [t[0][2:]] if t[0].startswith('S:') else []
            for c in t[1]: r += lits(c)
            return r
        strs = [s for s in lits(tr) if s]
        nums = []
        def nlits(t):
            r = [float(t[0][2:])] if t[0].startswith('N:') else []
            for c in t[1]: r += nlits(c)
            return r
        nums = [x for x in nlits(tr) if abs(x) < 1e15]
        smp = srv.call('sample', keys=ks, n=nrows + 20, seed=rnd.randrange(10 ** 6), extra=nums, strs=strs)
        rows_in = smp['rows']
        ev = srv.call('eval', names=names, cand=ex, rows=rows_in)['outs']
        rows = [{'in': a, 'out': o['v']} for a, o in zip(rows_in, ev) if o is not None]
        if len(rows) < max(12, int(0.7 * len(rows_in))): stats['err'] += 1; continue
        # outputs must be inside the declared out sort (opaque pass-through values are fine)
        if not all(inkey_out(r['out'], ok) for r in rows): stats['err'] += 1; continue
        nf = sum(1 for r in rows if isfail(r['out']))
        if nf and (nf < 0.1 * len(rows) or nf > 0.6 * len(rows)): stats['err'] += 1; continue
        outs = set(('$fail' if isfail(r['out']) else json.dumps(r['out'], sort_keys=True)) for r in rows)
        if len(outs) < 3 and not (ok == 'bool' and len(outs) == 2): stats['const'] += 1; continue
        # not identity on first input
        if all(json.dumps(r['out'], sort_keys=True) == json.dumps(r['in'][0], sort_keys=True) for r in rows) and rnd.random() < 0.9: stats['const'] += 1; continue
        out.append(dict(scope=list(zip(names, ks)), out=ok, tree=tr, expr=ex, rows=rows[:nrows])); stats['ok'] += 1
    return out, stats

if __name__ == '__main__':
    n = int(sys.argv[1]); outp = sys.argv[2]; seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    idle(); voc = load_vocab(); srv = Srv(); sigs = real_sigs(voc); t0 = time.time()
    items, st = make(n, seed, voc, srv, sigs)
    pickle.dump(items, open(outp, 'wb')); srv.close()
    print('items', len(items), st, '%.0fs' % (time.time() - t0))
    sz = [len(L.show(i['tree'])) for i in items]; print('mean tree str len', np.mean(sz))
    for it in items[:6]: print(it['scope'], it['out'][:30], L.show(it['tree'])[:150])
