import numpy as np, jax, jax.numpy as jnp, math, random, time
from model2 import *
from common2 import *

def decode_batch(dec, p, A, idx, T, root_arr, key=None, temp=None):
    enc = np.zeros((len(idx), T), np.int32); enc[:, :min(T, A['enc'].shape[1])] = A['enc'][idx][:, :T]
    numv = np.full((len(idx), T), np.nan, np.float32); numv[:, :min(T, A['numv'].shape[1])] = A['numv'][idx][:, :T]
    eord = np.zeros((len(idx), T), np.int32); eord[:, :min(T, A['eord'].shape[1])] = A['eord'][idx][:, :T]
    out = dec(p, jnp.array(enc), jnp.array(eord), jnp.array(numv), jnp.array(A['ptypes'][idx].astype(np.int32)), jnp.array(root_arr), key if key is not None else jax.random.PRNGKey(0), jnp.array(temp if temp is not None else np.zeros(len(idx), np.float32)))
    return [np.array(x) for x in out]

RIN = [[random.Random(7).uniform(-1, 1) for _ in range(8)]]
def rand_inputs(ptypes, rnd, n=60):
    sp = [0, 1, -1, 2, 3, 7, 10, 12, 24, 100, 255, 256, 360, 365, 1000, 0.5, -0.5, 1e9, float('nan'), float('inf'), float('-inf')]
    outs = []
    for _ in range(n):
        a = []
        for t in ptypes:
            if t == 'n': a.append(rnd.choice(sp) if rnd.random() < 0.6 else float(rnd.randint(-50, 500)))
            else: a.append(rnd.random() < 0.5)
        outs.append(a)
    return outs
def sem_same(o1, o2, ptypes, seed=3):
    rnd = random.Random(seed)
    for a in rand_inputs(ptypes, rnd):
        x, y = evaluate(o1, a), evaluate(o2, a)
        if isinstance(x, float) and isinstance(y, float) and x != x and y != y: continue
        if x != y or type(x) != type(y): return False
    return True

def run_set(dec, p, A, meta, B=128, S=96, T_small=64, label='', want_objs=False):
    """greedy decode; replay each result through the TRUSTED machine; compare with the lifter's object."""
    n = len(meta); order = np.argsort(A['tlen']); res = [None] * n; t0 = time.time()
    for s in range(0, n, B):
        idx = order[s:s + B]
        if len(idx) < B: idx = np.concatenate([idx, np.repeat(idx[-1:], B - len(idx))])
        T = T_small if A['tlen'][idx].max() <= T_small else 192
        roots = np.array([0 if meta[i]['root'] == 'n' else 1 for i in idx], np.int32)
        om, op, sp, steps = decode_batch(dec, p, A, idx, T, roots)
        for r, i in enumerate(idx):
            if res[i] is not None: continue
            m = meta[i]; L = int((om[r] >= 0).sum()); ms = []
            for k in range(L):
                if om[r, k] == LITID: ms.append(('LIT', float(m['nums'][int(A['eord'][i][op[r, k]])])))
                else: ms.append((NAMES[om[r, k]], None))
            rec = dict(moves=ms, legal=False, exact=False, sem=False)
            try:
                obj = moves_to_obj(ms, m['ptypes'], m['root']); rec['legal'] = True
                rec['exact'] = same_obj(obj, m['obj']); rec['sem'] = rec['exact'] or sem_same(obj, m['obj'], m['ptypes'])
                if want_objs: rec['obj'] = obj
            except (ValueError, KeyError, IndexError): pass
            res[i] = rec
    return res

def summarize(res, label):
    n = len(res); lg = sum(r['legal'] for r in res); ex = sum(r['exact'] for r in res); se = sum(r['sem'] for r in res)
    print('%-34s n=%5d  legal %5.1f%%  same object %5.1f%%  same behaviour %5.1f%%' % (label, n, 100 * lg / n, 100 * ex / n, 100 * se / n), flush=True)
    return dict(n=n, legal=lg / n, exact=ex / n, sem=se / n)
