import os, sys, numpy as np, jax, jax.numpy as jnp, pickle
os.environ.setdefault('MCFG', '64,4,16,192,2,2')
from model2 import *
from common2 import *
import evalutil2 as ev
name, which = sys.argv[1], sys.argv[2]
p = jax.tree_util.tree_map(jnp.array, pickle.load(open('ckpt2_%s.pkl' % name, 'rb'))); dec = make_decoder(96)
A = dict(np.load('data/v2_%s.npz' % which)); M = pickle.load(open('data/v2_%s.meta.pkl' % which, 'rb'))
res = ev.run_set(dec, p, A, M); ev.summarize(res, '%s on %s' % (name, which))
bad = [(m['src'], r) for m, r in zip(M, res) if not r['exact']]
for s, r in bad[:int(os.environ.get('SHOW', '0'))]: print('--', s.replace('\n', ' ')[:200], '| legal', r['legal'], 'same behaviour', r['sem'])
