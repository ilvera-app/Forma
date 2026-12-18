import numpy as np, struct, sys, os, pickle, jax, jax.numpy as jnp
os.environ.setdefault('MCFG', '64,4,16,192,2,2')
from model2 import *
from common2 import *
import evalutil2 as ev
name, which = sys.argv[1], sys.argv[2]
p = jax.tree_util.tree_map(jnp.array, pickle.load(open('ckpt2_%s.pkl' % name, 'rb'))); dec = make_decoder(96)
A = dict(np.load('data/v2_%s.npz' % which)); M = pickle.load(open('data/v2_%s.meta.pkl' % which, 'rb')); sel = np.load('c/sel_%s.npy' % which)
buf = open('c/out_%s.bin' % which, 'rb').read(); n = struct.unpack_from('i', buf, 0)[0]; off = 4; C = []
for k in range(n):
    L = struct.unpack_from('i', buf, off)[0]; off += 4
    mv = struct.unpack_from('%di' % L, buf, off); off += 4 * L; pos = struct.unpack_from('%di' % L, buf, off); off += 4 * L; C.append((mv, pos))
bad = 0; order = np.argsort(A['tlen'][sel]); J = [None] * n
for s0 in range(0, n, 100):
    ix = order[s0:s0 + 100]; idx = sel[ix]; T = 64 if A['tlen'][idx].max() <= 64 else 192
    roots = np.array([0 if M[i]['root'] == 'n' else 1 for i in idx], np.int32)
    om, op, sp, st = ev.decode_batch(dec, p, A, idx, T, roots)
    for r, k in enumerate(ix):
        L = int((om[r] >= 0).sum()); J[k] = (tuple(int(x) for x in om[r][:L]), tuple(int(x) for x in op[r][:L]))
for k in range(n):
    # same move sequence; pointers may point to different positions only if they hold the same number ordinal (we compare moves and pointed ordinals)
    cm, cp = C[k]; jm, jp = J[k]; i = sel[k]
    ok = tuple(cm) == jm and all((a == b) or (a >= 0 and b >= 0 and A['eord'][i][a] == A['eord'][i][b]) for a, b in zip(cp, jp))
    bad += (not ok)
print('C runtime vs JAX decoder on %d functions: different move sequences: %d' % (n, bad))
