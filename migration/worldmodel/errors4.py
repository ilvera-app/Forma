import os, sys, numpy as np, jax, jax.numpy as jnp, pickle, collections
os.environ.setdefault('MCFG', '64,4,16,192,2,2')
from model2 import *
from common2 import *
import evalutil2 as ev
name, which = sys.argv[1], sys.argv[2]
p = jax.tree_util.tree_map(jnp.array, pickle.load(open('ckpt2_%s.pkl' % name, 'rb'))); dec = make_decoder(96)
A = dict(np.load('data/v2_%s.npz' % which)); M = pickle.load(open('data/v2_%s.meta.pkl' % which, 'rb'))
res = ev.run_set(dec, p, A, M)
norm = lambda m: (m[0], None) if m[0] in ('INF', 'NAN') else m
edges = [0, 8, 16, 32, 48, 64, 96]
reach = collections.Counter(); fail = collections.Counter(); kinds = collections.Counter(); pairs = collections.Counter(); ex = []
for r, m in zip(res, M):
    truth = obj_to_moves(m['obj']); L = len(truth)
    got = r['moves']; fe = None
    if not r['legal']: fe = min(len(got), L) - 1 if got else 0
    else:
        for i, (a, t) in enumerate(zip(got, truth)):
            if norm(a) != norm(t): fe = i; break
        if fe is None and len(got) != L: fe = min(len(got), L)
    for b in range(len(edges) - 1):
        lo, hi = edges[b], edges[b + 1]
        if L > lo:                       # the right answer has a move in this bucket
            if fe is None or fe >= lo:   # model still right up to this bucket
                reach[b] += 1
                if fe is not None and fe < hi: fail[b] += 1
    if fe is not None and fe < L:
        t = truth[fe]; a = got[fe] if fe < len(got) else None
        if t[0] != 'LIT' and a is not None and a[0] != 'LIT': pairs['%s->%s' % (t[0], a[0])] += 1
        if t[0] == 'INF' and a is not None and a[0] == 'INF' and len(ex) < 3: ex.append((t, a))
        kinds['truth %s / got %s' % ('number' if t[0] == 'LIT' else 'op', 'none' if a is None else 'number' if a[0] == 'LIT' else 'op')] += 1
print(name, which, 'N=', len(M))
for b in range(len(edges) - 1):
    n = reach[b]; f = fail[b]
    if n: print('moves %2d-%2d: still right at start %5d, first error inside %4d  -> hazard %.2f%% per bucket, %.3f%% per move' % (edges[b], edges[b+1], n, f, 100 * f / n, 100 * f / n / (edges[b+1] - edges[b])))
print(dict(kinds))
print(pairs.most_common(14))
print(ex[:3])
