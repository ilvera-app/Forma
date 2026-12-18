"""net.py: the tree decoder network (numpy): node context features + spec vector -> distribution over the concept vocabulary."""
import numpy as np
import m16lib as L

SLOTS = 8; DEPTHS = 16; PENDS = 13; NS = 25

class Dims:
    def __init__(self, voc, Dz):
        V = voc.V; NT = voc.NT
        self.V = V; self.NT = NT; self.Dz = Dz
        self.o_par = 0; self.o_gp = V + 1; self.o_sib = 2 * (V + 1); o = 3 * (V + 1)
        self.o_T = o; o += NT
        self.o_slot = o; o += SLOTS
        self.o_dep = o; o += DEPTHS
        self.o_b = o; o += 3 * (NT + 1)
        self.o_pend = o; o += PENDS
        self.o_ns = o; o += NS
        self.o_bag = o; o += V
        self.Dn = o

def node_features(dm, par, gp, sib, slot, T, dep, b0, b1, b2, pend, ns, bag):
    """all args: int arrays of length M (bag: M x V float). returns M x Dn float32"""
    M = len(par); X = np.zeros((M, dm.Dn), np.float32); r = np.arange(M)
    X[r, dm.o_par + par] = 1; X[r, dm.o_gp + gp] = 1; X[r, dm.o_sib + sib] = 1
    X[r, dm.o_T + T] = 1; X[r, dm.o_slot + slot] = 1; X[r, dm.o_dep + dep] = 1
    X[r, dm.o_b + b0] = 1; X[r, dm.o_b + (dm.NT + 1) + b1] = 1; X[r, dm.o_b + 2 * (dm.NT + 1) + b2] = 1
    X[r, dm.o_pend + np.minimum(pend, PENDS - 1)] = 1; X[r, dm.o_ns + np.minimum(ns, NS - 1)] = 1
    X[:, dm.o_bag:dm.o_bag + dm.V] = np.minimum(bag, 3) / 2.0
    return X

class Net:
    def __init__(self, dm, H=512, seed=0):
        R = np.random.RandomState(seed); self.dm = dm; self.H = H
        s = lambda a, b: (R.randn(a, b) * np.sqrt(2.0 / a)).astype(np.float32)
        self.p = {'Wn': s(dm.Dn, H), 'Wz': s(dm.Dz, H), 'b1': np.zeros(H, np.float32), 'W2': s(H, H), 'b2': np.zeros(H, np.float32),
                  'W3': (R.randn(H, dm.V) * 0.02).astype(np.float32), 'b3': np.zeros(dm.V, np.float32)}
        self.m = {k: np.zeros_like(v) for k, v in self.p.items()}; self.v = {k: np.zeros_like(v) for k, v in self.p.items()}; self.t = 0

    def zproj(self, Z): return Z @ self.p['Wz']

    def forward_from(self, X, P, idx, mask, train=False, rng=None):
        p = self.p
        h1 = X @ p['Wn'] + P[idx] + p['b1']; a1 = np.maximum(h1, 0)
        if train:
            dm1 = (rng.rand(*a1.shape) > 0.1).astype(np.float32) / 0.9; a1 = a1 * dm1
        else: dm1 = None
        h2 = a1 @ p['W2'] + p['b2']; a2 = np.maximum(h2, 0)
        lg = a2 @ p['W3'] + p['b3']
        lg = np.where(mask, lg, -1e9)
        return lg, (X, idx, h1, a1, dm1, h2, a2)

    def loss_grad(self, Z, X, idx, mask, tgt, rng):
        p = self.p; P = Z @ p['Wz']
        lg, (X, idx, h1, a1, dm1, h2, a2) = self.forward_from(X, P, idx, mask, True, rng)
        lg = lg - lg.max(1, keepdims=True); e = np.exp(lg); pr = e / e.sum(1, keepdims=True)
        M = len(tgt); loss = -np.log(pr[np.arange(M), tgt] + 1e-12).mean()
        acc = (pr.argmax(1) == tgt).mean()
        d = pr.copy(); d[np.arange(M), tgt] -= 1; d /= M
        g = {}
        g['W3'] = a2.T @ d; g['b3'] = d.sum(0)
        da2 = d @ p['W3'].T; dh2 = da2 * (h2 > 0)
        g['W2'] = a1.T @ dh2; g['b2'] = dh2.sum(0)
        da1 = (dh2 @ p['W2'].T) * dm1; dh1 = da1 * (h1 > 0)
        g['Wn'] = X.T @ dh1; g['b1'] = dh1.sum(0)
        dP = np.zeros_like(P); np.add.at(dP, idx, dh1)
        g['Wz'] = Z.T @ dP
        return loss, acc, g

    def step(self, g, lr, wd=1e-5):
        self.t += 1; b1, b2 = 0.9, 0.999
        for k in self.p:
            self.m[k] = b1 * self.m[k] + (1 - b1) * g[k]; self.v[k] = b2 * self.v[k] + (1 - b2) * g[k] ** 2
            mh = self.m[k] / (1 - b1 ** self.t); vh = self.v[k] / (1 - b2 ** self.t)
            self.p[k] -= lr * (mh / (np.sqrt(vh) + 1e-8) + (wd * self.p[k] if k[0] == 'W' else 0))

    def save(self, path): np.savez(path, **self.p)
    def load(self, path):
        d = np.load(path)
        for k in self.p: self.p[k] = d[k]
