import os, numpy as np, jax, jax.numpy as jnp, pickle, sys, random
os.environ.setdefault('MCFG', '64,4,16,192,2,2')
from model2 import *
from common2 import *
import evalutil2 as ev
p = jax.tree_util.tree_map(jnp.array, pickle.load(open('ckpt2_v2a.pkl', 'rb'))); dec = make_decoder(96)
A = dict(np.load('data/v2_test.npz')); M = pickle.load(open('data/v2_test.meta.pkl', 'rb'))
sel = np.arange(0, 800); A = {k: v[sel] for k, v in A.items()}; M = M[:800]
res = ev.run_set(dec, p, A, M)
k = 0
for r, m in zip(res, M):
    if r['exact'] or not r['legal']: continue
    truth = obj_to_moves(m['obj']); 
    for i, (a, t) in enumerate(zip(r['moves'], truth)):
        if a[0] == 'LIT' and t[0] == 'LIT' and a[1] != t[1]:
            print(m['src'].replace('\n', ' ')[:230]); print('  numbers in source:', m['nums']); print('  truth literals  :', [v for n, v in truth if n == 'LIT']); print('  model literals  :', [v for n, v in r['moves'] if n == 'LIT'])
            print('  first wrong at move', i, 'of', len(truth)); k += 1; break
    if k >= 7: break
