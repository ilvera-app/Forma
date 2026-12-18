import numpy as np, jax, jax.numpy as jnp, time, pickle, sys, math, os
from model2 import *
from common2 import *
import evalutil2 as evalutil
BUDGET = float(sys.argv[1]) * 60 if len(sys.argv) > 1 else 60.0
NAME = sys.argv[2] if len(sys.argv) > 2 else 'run1'
BENCH = len(sys.argv) > 3 and sys.argv[3] == 'bench'
A = dict(np.load(os.environ.get('TRAIN', 'data/v2_train.npz')))
N = A['enc'].shape[0]
tb = np.where(A['tlen'] <= 40, 40, np.where(A['tlen'] <= 72, 72, 192)); sb = np.where(A['slen'] <= 16, 16, np.where(A['slen'] <= 32, 32, 96))
buckets = {}
for i in range(N): buckets.setdefault((int(tb[i]), int(sb[i])), []).append(i)
for k in buckets: buckets[k] = np.array(buckets[k])
print('buckets', {k: len(v) for k, v in sorted(buckets.items())}, flush=True)
keys = list(buckets); w = np.array([len(buckets[k]) ** 0.5 for k in keys], float); w /= w.sum()
rng = np.random.default_rng(0)
def batch(k):
    T, S = k; B = int(min(128, max(16, 9000 // (T + S))))
    idx = rng.choice(buckets[k], B, replace=False if len(buckets[k]) >= B else True)
    d = {'eord': A['eord'][idx][:, :T].astype(np.int32), 'tgt_ord': A['tgt_ord'][idx][:, :S].astype(np.int32), 'last1': A['last1'][idx][:, :S].astype(np.int32), 'enc': A['enc'][idx][:, :T].astype(np.int32), 'numv': A['numv'][idx][:, :T], 'ptypes': A['ptypes'][idx].astype(np.int32),
         'tgt_move': A['tgt_move'][idx][:, :S].astype(np.int32), 'tgt_val': A['tgt_val'][idx][:, :S], 'hole': A['hole'][idx][:, :S].astype(np.int32),
         'par': A['par'][idx][:, :S].astype(np.int32), 'cidx': A['cidx'][idx][:, :S].astype(np.int32)}
    return {a: jnp.array(b) for a, b in d.items()}
p = init(jax.random.PRNGKey(0))
if os.environ.get('INIT'): p = jax.tree_util.tree_map(jnp.array, pickle.load(open(os.environ['INIT'], 'rb'))); print('warm start from', os.environ['INIT'], flush=True)
m1 = jax.tree_util.tree_map(jnp.zeros_like, p); m2 = jax.tree_util.tree_map(jnp.zeros_like, p)
@jax.jit
def step(p, m1, m2, b, lr, t):
    (l, acc), g = jax.value_and_grad(loss_fn, has_aux=True)(p, b)
    gn = jnp.sqrt(sum((x ** 2).sum() for x in jax.tree_util.tree_leaves(g)))
    sc = jnp.minimum(1.0, 1.0 / (gn + 1e-6))
    g = jax.tree_util.tree_map(lambda x: x * sc, g)
    b1, b2 = 0.9, 0.98
    m1 = jax.tree_util.tree_map(lambda m, x: b1 * m + (1 - b1) * x, m1, g)
    m2 = jax.tree_util.tree_map(lambda m, x: b2 * m + (1 - b2) * x * x, m2, g)
    p = jax.tree_util.tree_map(lambda w_, a, c: w_ - lr * (a / (1 - b1 ** t)) / (jnp.sqrt(c / (1 - b2 ** t)) + 1e-8), p, m1, m2)
    return p, m1, m2, l, acc
T0 = time.time(); t = 0; PEAK = float(os.environ.get('PEAK', '2e-3'))
test = dict(np.load('data/v2_test.npz')); tmeta = pickle.load(open('data/v2_test.meta.pkl', 'rb'))
large = dict(np.load('data/v2_large.npz')); lmeta = pickle.load(open('data/v2_large.meta.pkl', 'rb'))
lsub = np.arange(0, 1900, 8); lA = {k: v[lsub] for k, v in large.items()}; lM = [lmeta[i] for i in lsub]
sub = np.arange(0, 512); tA = {k: v[sub] for k, v in test.items()}; tM = [tmeta[i] for i in sub]
dec = make_decoder(96)
ema = None; last_eval = time.time()
while True:
    el = time.time() - T0
    if el > BUDGET or (BENCH and t >= 150): break
    frac = el / BUDGET
    lr = PEAK * min(1.0, (t + 1) / 300) * (0.03 + 0.97 * 0.5 * (1 + math.cos(math.pi * frac)))
    k = keys[rng.choice(len(keys), p=w)]
    t += 1
    p, m1, m2, l, acc = step(p, m1, m2, batch(k), lr, float(t))
    if t % 100 == 0:
        l, acc = float(l), float(acc); ema = l if ema is None else 0.9 * ema + 0.1 * l
        print('step %6d  %5.0fs  lr %.2e  loss %.4f  move-acc %.3f' % (t, el, lr, l, acc), flush=True)
    if (t % int(os.environ.get('EVERY', '1500')) == 0) and not BENCH:
        pickle.dump(jax.device_get(p), open('ckpt2_%s.pkl' % NAME, 'wb'))
        r = evalutil.run_set(dec, p, tA, tM); evalutil.summarize(r, 'held-out (512) step %d  %.0fs' % (t, time.time() - T0)); r = evalutil.run_set(dec, p, lA, lM); evalutil.summarize(r, 'held-out bigger (%d) step %d' % (len(lM), t))
print('steps', t, 'seconds %.0f' % (time.time() - T0), 'steps/s %.2f' % (t / (time.time() - T0)))
if not BENCH: pickle.dump(jax.device_get(p), open('ckpt2_%s.pkl' % NAME, 'wb')); print('SAVED')
