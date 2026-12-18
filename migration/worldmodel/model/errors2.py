import numpy as np, jax, jax.numpy as jnp, pickle, collections
from model import *
from common import *
import evalutil
p = jax.tree_util.tree_map(jnp.array, pickle.load(open('ckpt_run1.pkl', 'rb'))); dec = make_decoder(96)
A = dict(np.load('data/test.npz')); M = pickle.load(open('data/test.meta.pkl', 'rb'))
res = evalutil.run_set(dec, p, A, M)
def feat(m):
    toks = m['toks']; nn = sum(1 for t in toks if t == 'NUM'); hasc = 'const' in toks
    truth = obj_to_moves(m['obj']); lits = [v for n, v in truth if n == 'LIT']
    dup = len(lits) != len(set(lits))
    return nn, hasc, dup
tab = collections.defaultdict(lambda: [0, 0])
for r, m in zip(res, M):
    nn, hasc, dup = feat(m)
    for key in ['numbers in source: %s' % ('0-1' if nn <= 1 else '2-3' if nn <= 3 else '4-6' if nn <= 6 else '7+'), 'has const: %s' % hasc, 'repeated value among literals: %s' % dup]:
        tab[key][1] += 1; tab[key][0] += r['exact']
for k in sorted(tab): print('%-45s %5.1f%% right of %d' % (k, 100 * tab[k][0] / tab[k][1], tab[k][1]))
# for wrong-literal errors: was the picked value one of the source numbers appearing elsewhere in the truth (alignment) or a number the truth never uses?
c = collections.Counter()
for r, m in zip(res, M):
    if r['exact'] or not r['legal']: continue
    truth = obj_to_moves(m['obj'])
    for a, t in zip(r['moves'], truth):
        if a[0] != t[0]: break
        if a[0] == 'LIT' and a[1] != t[1]:
            tl = set(v for n, v in truth if n == 'LIT')
            c['picked a number the right answer also uses (wrong place)' if a[1] in tl else 'picked a number the right answer never uses'] += 1; break
print(dict(c))
