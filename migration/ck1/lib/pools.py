"""pools.py: cause-test pools from gpu/data/all (G1). Writes index arrays into gpu2/data/pools/.
real = src 0. factory raw = src>0. size-matched = factory re-drawn so the size histogram equals the real one.
shape-matched = factory re-drawn by importance weights from a real-vs-factory classifier on (token bag, size, signature)."""
import os, sys, numpy as np, torch
from common import *
torch.set_num_threads(2)
A = os.environ.get('G1ALL', (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/gpu/data/all')); O = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/gpu2/data/pools')
os.makedirs(O, exist_ok=True)
voc = load_vocab(); V = voc.V
src = np.load(A + '/src.npy'); size = np.load(A + '/size.npy'); off = np.load(A + '/off.npy'); S = np.load(A + '/steps.npy', mmap_mode='r'); sc = np.load(A + '/scope.npy')
N = len(src); rng = np.random.RandomState(1)
real = np.where(src == 0)[0]; fact = np.where(src > 0)[0]
np.save(O + '/real.npy', real)
NT = 100000
def sub(a, n): return np.sort(rng.choice(a, min(n, len(a)), replace=False))
np.save(O + '/fact_raw.npy', sub(fact, NT))
# size matched
cap = lambda s: np.minimum(s, 25)
rh = np.bincount(cap(size[real]), minlength=26) / len(real); fs = cap(size[fact]); out = []
for s in range(1, 26):
    idx = fact[fs == s]; k = int(round(rh[s] * NT))
    if k and len(idx): out.append(rng.choice(idx, min(k, len(idx)), replace=False))
out = np.sort(np.concatenate(out)); np.save(O + '/fact_size.npy', out); print('size matched', len(out))
# features
def feats(ids):
    X = np.zeros((len(ids), V + 30 + 7 * 40), np.float32)
    for j, i in enumerate(ids):
        st = np.asarray(S[off[i]:off[i + 1]]); np.add.at(X[j], st[:, 12].astype(np.int64), 1)
        X[j, V + min(size[i], 29)] = 1
        for k in range(6): X[j, V + 30 + k * 40 + min(sc[i, k], 39)] = 1
        X[j, V + 30 + 6 * 40 + min(st[0, 4], 39)] = 1
    X[:, :V] = np.log1p(X[:, :V]); return X
fr = sub(real, 40000); ff = sub(fact, 60000)
Xr = feats(fr); Xf = feats(ff); X = torch.tensor(np.vstack([Xr, Xf])); y = torch.tensor(np.r_[np.ones(len(Xr)), np.zeros(len(Xf))], dtype=torch.float32)
p = torch.tensor(rng.permutation(len(X))); X = X[p]; y = y[p]; ntr = int(len(X) * 0.85)
m = torch.nn.Sequential(torch.nn.Linear(X.shape[1], 128), torch.nn.ReLU(), torch.nn.Linear(128, 1)); o = torch.optim.Adam(m.parameters(), 2e-3, weight_decay=1e-5)
for ep in range(12):
    pm = torch.randperm(ntr)
    for b in range(0, ntr, 512):
        ii = pm[b:b + 512]; o.zero_grad(); l = torch.nn.functional.binary_cross_entropy_with_logits(m(X[ii]).squeeze(1), y[ii]); l.backward(); o.step()
    with torch.no_grad(): pr = (m(X[ntr:]).squeeze(1) > 0).float(); print(ep, 'val acc', (pr == y[ntr:]).float().mean().item(), flush=True)
cand = sub(fact, 200000); w = []
with torch.no_grad():
    for b in range(0, len(cand), 5000):
        lg = m(torch.tensor(feats(cand[b:b + 5000]))).squeeze(1); w.append(torch.exp(lg).numpy())   # odds real/fact
w = np.clip(np.concatenate(w), 0, 20); print('weights mean', w.mean(), 'ess', w.sum() ** 2 / (w ** 2).sum())
pick = np.sort(rng.choice(cand, NT, replace=False, p=w / w.sum())); np.save(O + '/fact_shape.npy', pick)
for nm, ids in [('real', real), ('raw', np.load(O + '/fact_raw.npy')), ('size', out), ('shape', pick)]:
    print(nm, len(ids), 'mean size', size[ids].mean(), 'hist', np.round(np.bincount(cap(size[ids]), minlength=26)[:14] / len(ids), 3))
