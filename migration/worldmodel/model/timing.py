import numpy as np, jax, jax.numpy as jnp, pickle, time, sys, json
from model import *
from common import *
name = sys.argv[1] if len(sys.argv) > 1 else 'run1'
p = jax.tree_util.tree_map(jnp.array, pickle.load(open('ckpt_%s.pkl' % name, 'rb')))
dec = make_decoder(96)
A = dict(np.load('data/real.npz')); M = pickle.load(open('data/real.meta.pkl', 'rb'))
def one(i, T):
    enc = np.zeros((1, T), np.int32); enc[0, :T] = A['enc'][i][:T]; nv = np.full((1, T), np.nan, np.float32); nv[0, :T] = A['numv'][i][:T]
    return (jnp.array(enc), jnp.array(nv), jnp.array(A['ptypes'][i:i + 1].astype(np.int32)), jnp.array([0 if M[i]['root'] == 'n' else 1], np.int32))
n = len(M); Tf = 64
# batch of 1: the cost of one function, all moves, on this 2-core machine
args = [one(i, Tf) for i in range(n)]
for a in args[:3]: jax.block_until_ready(dec(p, *a))     # warm up / compile
ts, mv = [], 0
for rep in range(3):
    for i, a in enumerate(args):
        t0 = time.perf_counter(); out = dec(p, *a); jax.block_until_ready(out); ts.append(time.perf_counter() - t0)
        if rep == 0: mv += int((np.array(out[0]) >= 0).sum())
tot = sum(ts) / 3; 
print('batch of 1  : %.2f ms per function, %.0f microseconds per move  (%d moves in %d functions)' % (1000 * tot / n, 1e6 * tot / mv, mv, n))
# batched: all 180 real functions, sorted by length so little padding is wasted, 90 at a time
order = np.argsort(A['slen']); B = 90; tb = 0.0; mvb = 0
for s0 in range(0, n, B):
    idx = order[s0:s0 + B]; Tb = 64
    enc = np.zeros((len(idx), Tb), np.int32); enc[:] = A['enc'][idx][:, :Tb]; nv = np.full((len(idx), Tb), np.nan, np.float32); nv[:] = A['numv'][idx][:, :Tb]
    a = (jnp.array(enc), jnp.array(nv), jnp.array(A['ptypes'][idx].astype(np.int32)), jnp.array(np.array([0 if M[i]['root'] == 'n' else 1 for i in idx], np.int32)))
    jax.block_until_ready(dec(p, *a)); t0 = time.perf_counter()
    for _ in range(5): out = dec(p, *a); jax.block_until_ready(out)
    tb += (time.perf_counter() - t0) / 5; mvb += int((np.array(out[0]) >= 0).sum())
print('batched (90 at a time, sorted by length): %.1f microseconds per function, %.1f microseconds per move' % (1e6 * tb / n, 1e6 * tb / mvb))
# the trusted legality machine in Python, per move
import random
t0 = time.perf_counter(); k = 0
for m in M:
    ms = obj_to_moves(m['obj']); 
    for _ in range(200): moves_to_obj(ms, m['ptypes'], m['root'])
    k += 200 * len(ms)
print('trusted legality machine (python, not the Lean kernel): %.2f microseconds per move' % (1e6 * (time.perf_counter() - t0) / k))
json.dump(dict(b1_ms_per_fn=1000 * tot / n, b1_us_per_move=1e6 * tot / mv, bat_us_per_fn=1e6 * tb / n, bat_us_per_move=1e6 * tb / mvb, moves=mv), open('timing_%s.json' % name, 'w'))
