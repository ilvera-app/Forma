import numpy as np, jax, jax.numpy as jnp, pickle, collections
from model import *
from common import *
import evalutil
p = jax.tree_util.tree_map(jnp.array, pickle.load(open('ckpt_run1.pkl', 'rb'))); dec = make_decoder(96)
for name in ['test', 'large']:
    A = dict(np.load('data/%s.npz' % name)); M = pickle.load(open('data/%s.meta.pkl' % name, 'rb'))
    res = evalutil.run_set(dec, p, A, M)
    why = collections.Counter(); bysize = collections.defaultdict(lambda: [0, 0])
    for r, m in zip(res, M):
        truth = obj_to_moves(m['obj']); sz = len(truth); b = 'moves<=8' if sz <= 8 else 'moves 9-16' if sz <= 16 else 'moves 17-32' if sz <= 32 else 'moves>32'
        bysize[b][1] += 1; bysize[b][0] += r['exact']
        if r['exact']: continue
        if not r['legal']:
            try: moves_to_obj(r['moves'], m['ptypes'], m['root'])
            except ValueError as e: why['illegal: ' + str(e)[:30]] += 1
            continue
        ms = r['moves']
        for i in range(min(len(ms), len(truth))):
            a, t = ms[i], truth[i]
            if a[0] != t[0]: why['wrong move kind (%s vs %s)' % ('pointer' if a[0] == 'LIT' else 'op', 'pointer' if t[0] == 'LIT' else 'op')] += 1; break
            if a[0] == 'LIT' and a[1] != t[1]: why['wrong literal picked'] += 1; break
        else: why['different length'] += 1
    print(name, dict(why)); print({k: '%.1f%% of %d' % (100 * v[0] / v[1], v[1]) for k, v in sorted(bysize.items())})
