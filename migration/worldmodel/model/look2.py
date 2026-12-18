import os, numpy as np, jax, jax.numpy as jnp, pickle, sys, collections
os.environ.setdefault('MCFG', '64,4,16,192,2,2')
from model2 import *
from common2 import *
import evalutil2 as ev
p = jax.tree_util.tree_map(jnp.array, pickle.load(open('ckpt2_v2a.pkl', 'rb'))); dec = make_decoder(96)
A = dict(np.load('data/v2_test.npz')); M = pickle.load(open('data/v2_test.meta.pkl', 'rb'))
res = ev.run_set(dec, p, A, M)
pairs = collections.Counter(); ex = collections.defaultdict(list)
for r, m in zip(res, M):
    if r['exact'] or not r['legal']: continue
    truth = obj_to_moves(m['obj'])
    for i, (a, t) in enumerate(zip(r['moves'], truth)):
        if a[0] != t[0]:
            pairs[(t[0], a[0])] += 1
            if len(ex[(t[0], a[0])]) < 2: ex[(t[0], a[0])].append((m['src'].replace('\n', ' ')[:170], i, len(truth)))
            break
print('most common mistakes (right move -> chosen move):')
for (t, a), c in pairs.most_common(8):
    print(' %4d  %s -> %s' % (c, t, a))
    for s, i, L in ex[(t, a)][:1]: print('        e.g. move %d of %d in: %s' % (i, L, s))
