import os, numpy as np, jax, jax.numpy as jnp, pickle, collections, sys
os.environ.setdefault('MCFG', '64,4,16,192,2,2')
from model2 import *
from common2 import *
import evalutil2 as ev
name = sys.argv[1]
p = jax.tree_util.tree_map(jnp.array, pickle.load(open('ckpt2_%s.pkl' % name, 'rb'))); dec = make_decoder(96)
for which in ['test']:
    A = dict(np.load('data/v2_%s.npz' % which)); M = pickle.load(open('data/v2_%s.meta.pkl' % which, 'rb'))
    res = ev.run_set(dec, p, A, M)
    why = collections.Counter(); bynum = collections.defaultdict(lambda: [0, 0]); first = collections.Counter()
    for r, m in zip(res, M):
        truth = obj_to_moves(m['obj']); nn = len(m['nums']); b = '0-1' if nn <= 1 else '2-3' if nn <= 3 else '4-6' if nn <= 6 else '7+'
        bynum[b][1] += 1; bynum[b][0] += r['exact']
        if r['exact']: continue
        if not r['legal']: why['not closed'] += 1; continue
        for i, (a, t) in enumerate(zip(r['moves'], truth)):
            if a[0] != t[0]: why['wrong move kind (%s vs %s)' % ('number' if a[0] == 'LIT' else 'op', 'number' if t[0] == 'LIT' else 'op')] += 1; break
            if a[0] == 'LIT' and a[1] != t[1]: why['wrong number picked'] += 1; break
        else: why['different length'] += 1
    print(which, {k: v for k, v in why.items()}); print({k: '%.1f%% of %d' % (100 * v[0] / v[1], v[1]) for k, v in sorted(bynum.items())})
