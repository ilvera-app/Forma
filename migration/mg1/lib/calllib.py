"""calllib.py (E120): CALL tokens for the M16 tree decoder. CALL0..CALL{KC-1} = k-th candidate callee (nearest earlier project function first).
Callee chosen by attention: score = (a2 @ Wq) . (z_callee @ Wk) / sqrt(d) + a2 @ wb + bk[k] + b0, added as extra logits next to the frozen net's V logits."""
import sys, json, math, numpy as np
import m16lib as L
KC = 32; DH = 64
CUR = dict(sig={}, slot={}, fret={}, fid={})
_k0 = L.Vocab.kids
def _kids(self, t, T):
    if t.startswith('CALL'): return [(x, None) for x in CUR['sig'][int(t[4:])][0]]
    return _k0(self, t, T)
L.Vocab.kids = _kids
_inf0 = L.infer
def _infer(e, ctx):
    if e[0] == 'call': return CUR['fret'][e[1]]
    return _inf0(e, ctx)
L.infer = _infer
_p0 = L.parse
def _parse(e, ctx, stack, scope_names):
    if e[0] == 'call': return ('CALL%d' % CUR['slot'][e[1]], [_parse(x, ctx, stack, scope_names) for x in e[2:]])
    return _p0(e, ctx, stack, scope_names)
L.parse = _parse
_b0 = L.build
def _build(tree, T, voc, scope, bound):
    if tree[0].startswith('CALL'):
        k = int(tree[0][4:]); ds = voc.kids(tree[0], T)
        return ['call', CUR['fid'][k]] + [_build(tree[1][i], ds[i][0], voc, scope, bound) for i in range(len(ds))]
    return _b0(tree, T, voc, scope, bound)
L.build = _build

def set_cands(voc, cands):
    """cands: list of dict(id, ptypes(keys), ret(key)) in slot order"""
    CUR['sig'] = {k: (c['ptypes'], c['ret']) for k, c in enumerate(cands)}; CUR['slot'] = {c['id']: k for k, c in enumerate(cands)}
    CUR['fret'] = {c['id']: c['ret'] for c in cands}; CUR['fid'] = {k: c['id'] for k, c in enumerate(cands)}
    for k in range(KC): voc.id['CALL%d' % k] = voc.V + k

class Head:
    def __init__(self, H, Dz, seed=0):
        R = np.random.RandomState(seed)
        self.p = dict(Wq=(R.randn(H, DH) * np.sqrt(1.0 / H)).astype(np.float32), Wk=(R.randn(Dz, DH) * np.sqrt(1.0 / Dz)).astype(np.float32),
                      wb=np.zeros(H, np.float32), bk=np.zeros(KC, np.float32), b0=np.full(1, -4.0, np.float32))
        self.m = {k: np.zeros_like(v) for k, v in self.p.items()}; self.v = {k: np.zeros_like(v) for k, v in self.p.items()}; self.t = 0
    def scores(self, a2, KZ):
        """a2 M x H; KZ M x KC x DH (callee keys) -> M x KC"""
        p = self.p; Q = a2 @ p['Wq']
        return np.einsum('md,mkd->mk', Q, KZ) / math.sqrt(DH) + (a2 @ p['wb'])[:, None] + p['bk'][None] + p['b0'][0]
    def step(self, g, lr, wd=1e-4):
        self.t += 1; b1, b2 = 0.9, 0.999
        for k in self.p:
            self.m[k] = b1 * self.m[k] + (1 - b1) * g[k]; self.v[k] = b2 * self.v[k] + (1 - b2) * g[k] ** 2
            mh = self.m[k] / (1 - b1 ** self.t); vh = self.v[k] / (1 - b2 ** self.t)
            self.p[k] -= lr * (mh / (np.sqrt(vh) + 1e-8) + (wd * self.p[k] if k[0] == 'W' else 0))
    def save(self, path): np.savez(path, **self.p)
    def load(self, path):
        d = np.load(path)
        for k in self.p: self.p[k] = d[k]
