"""tnet.py: PyTorch port of the tree decoder (same architecture as numpy net.py), device-agnostic.
Layout of the node feature vector is IDENTICAL to net.node_features (one-hot blocks + bag). layers=2 is exactly the numpy net (Wn,Wz,b1 | W2,b2 | W3,b3);
layers>2 adds residual ReLU blocks after W2. Training batches are built on the device from index arrays (no per-step python)."""
import json, math, os, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
import m16lib as L
from net import Dims, SLOTS, DEPTHS, PENDS, NS

KC = 32; DH = 64
COLS = ['par', 'gp', 'sib', 'slot', 'T', 'dep', 'b0', 'b1', 'b2', 'b3', 'pend', 'ns', 'tgt']
CI = {c: i for i, c in enumerate(COLS)}

class TNet(nn.Module):
    def __init__(self, dm, H=512, layers=2, drop=0.1, call=False):
        super().__init__()
        self.dm = dm; self.H = H; self.layers = layers; self.drop = drop; self.hascall = call
        if call:
            self.Wq = nn.Linear(H, DH, bias=False); self.Wk = nn.Linear(dm.Dz, DH, bias=False); self.wb = nn.Linear(H, 1, bias=False)
            self.bk = nn.Parameter(torch.zeros(KC)); self.b0 = nn.Parameter(torch.full((1,), -4.0))
            nn.init.normal_(self.Wq.weight, 0, math.sqrt(1.0 / H)); nn.init.normal_(self.Wk.weight, 0, math.sqrt(1.0 / dm.Dz)); nn.init.zeros_(self.wb.weight)
        self.Wn = nn.Linear(dm.Dn, H, bias=False); self.Wz = nn.Linear(dm.Dz, H, bias=False); self.b1 = nn.Parameter(torch.zeros(H))
        self.W2 = nn.Linear(H, H); self.W3 = nn.Linear(H, dm.V)
        self.mid = nn.ModuleList([nn.Linear(H, H) for _ in range(layers - 2)])
        for m in [self.Wn, self.Wz, self.W2]: nn.init.normal_(m.weight, 0, math.sqrt(2.0 / m.weight.shape[1]))
        for m in self.mid: nn.init.normal_(m.weight, 0, 0.5 * math.sqrt(2.0 / H)); nn.init.zeros_(m.bias)
        nn.init.zeros_(self.W2.bias); nn.init.normal_(self.W3.weight, 0, 0.02); nn.init.zeros_(self.W3.bias)
        self.register_buffer('o', torch.tensor([dm.o_par, dm.o_gp, dm.o_sib, dm.o_T, dm.o_slot, dm.o_dep, dm.o_b, dm.o_b + dm.NT + 1, dm.o_b + 2 * (dm.NT + 1), dm.o_pend, dm.o_ns], dtype=torch.long))
    def nparams(self): return sum(p.numel() for p in self.parameters())
    def zproj(self, Z): return self.Wz(Z)
    def trunk(self, X, P, ret_a=False):
        a1 = F.relu(self.Wn(X) + P + self.b1)
        a1 = F.dropout(a1, self.drop, self.training)
        a = F.relu(self.W2(a1))
        for m in self.mid: a = a + F.relu(m(a))
        return (self.W3(a), a) if ret_a else self.W3(a)
    def callscores(self, a, owner, CZ, cret, T):
        """a (M,H); CZ (B,KC,Dz) callee spec vectors; cret (B,KC) callee return type id (NT = none); T (M,) type id of the hole -> (M,KC) masked scores"""
        KZ = self.Wk(CZ)[owner]; Q = self.Wq(a)
        sc = torch.einsum('md,mkd->mk', Q, KZ) / math.sqrt(DH) + self.wb(a) + self.bk[None] + self.b0
        return sc.masked_fill(~(cret[owner] == T[:, None]), -1e9)
    def forward_full(self, X, P, mask, owner, CZ, cret, T):
        lg, a = self.trunk(X, P, True); lg = lg.masked_fill(~mask, -1e9)
        if not self.hascall: return lg
        return torch.cat([lg, self.callscores(a, owner, CZ, cret, T)], 1)
    def forward(self, X, P, mask):
        return self.trunk(X, P).masked_fill(~mask, -1e9)

def feats(dm, c, bag):
    """c: dict of long tensors (M,) -> X (M,Dn). bag (M,V) float counts."""
    M = c['par'].shape[0]; X = torch.zeros(M, dm.Dn, device=bag.device); r = torch.arange(M, device=bag.device)
    NT1 = dm.NT + 1
    for k, off in [('par', dm.o_par), ('gp', dm.o_gp), ('sib', dm.o_sib), ('T', dm.o_T), ('slot', dm.o_slot), ('dep', dm.o_dep), ('b0', dm.o_b), ('b1', dm.o_b + NT1), ('b2', dm.o_b + 2 * NT1)]:
        X[r, off + c[k]] = 1
    X[r, dm.o_pend + c['pend'].clamp(max=PENDS - 1)] = 1; X[r, dm.o_ns + c['ns'].clamp(max=NS - 1)] = 1
    X[:, dm.o_bag:dm.o_bag + dm.V] = bag.clamp(max=3) / 2.0
    return X

class Data:
    """step arrays + Z for training. dir has steps.npy (S,13 int16), off.npy, scope.npy (N,6 int16), Z.npy (N,K,Dz f16, memmap)."""
    def __init__(self, d, voc, mmap=True, pool=None, maxn=None):
        self.d = d; self.S = np.load(d + '/steps.npy', mmap_mode='r' if mmap else None); self.off = np.load(d + '/off.npy'); self.scope = np.load(d + '/scope.npy')
        self.Z = np.load(d + '/Z.npy', mmap_mode='r' if mmap else None); self.NF = len(self.off) - 1; self.K = self.Z.shape[1]; self.Dz = self.Z.shape[2]
        if not mmap: self.S = np.asarray(self.S)
        self.pool = np.random.RandomState(123).permutation(self.NF) if (pool is None and maxn is not None) else (np.arange(self.NF) if pool is None else np.asarray(pool))
        if maxn is not None: self.pool = self.pool[:maxn]
        self.N = len(self.pool)
    def batch(self, ids, rng, dev, base_masks, V, NT):
        ids = np.sort(self.pool[ids]); lens = self.off[ids + 1] - self.off[ids]; tot = int(lens.sum())
        start = np.repeat(self.off[ids] - (np.cumsum(lens) - lens), lens) + np.arange(tot)
        S = torch.from_numpy(np.asarray(self.S[start]).astype(np.int64)).to(dev)
        owner = torch.from_numpy(np.repeat(np.arange(len(ids)), lens)).to(dev)
        zi = rng.randint(0, self.K, len(ids)); Z = torch.from_numpy(np.stack([self.Z[i, k] for i, k in zip(ids, zi)]).astype(np.float32)).to(dev)
        sc = torch.from_numpy(self.scope[ids].astype(np.int64)).to(dev)
        return S, owner, Z, sc, torch.from_numpy(lens).to(dev)

def make_masks(voc, dev):
    """base[T] (NT,V) bool without IN/B tokens; plus ids of IN0..5 / B0..3"""
    base = torch.tensor(np.stack([voc.mask(t, [], []) for t in voc.types]), dtype=torch.bool, device=dev)
    inid = torch.tensor([voc.id['IN%d' % k] for k in range(6)], device=dev); bid = torch.tensor([voc.id['B%d' % k] for k in range(4)], device=dev)
    return base, inid, bid

def step_mask(base, inid, bid, T, sc_owner, b4):
    """T (M,), sc_owner (M,6) scope type ids (NT pad), b4 (M,4)"""
    m = base[T].clone(); M = T.shape[0]; r = torch.arange(M, device=T.device)
    for k in range(6): m[r, inid[k]] = sc_owner[:, k] == T
    for k in range(4): m[r, bid[k]] = b4[:, k] == T
    return m

def build_inputs(net, dm, batch, bm, V, NT):
    S, owner, Z, sc, lens = batch[:5]; M = S.shape[0]
    c = {k: S[:, CI[k]] for k in COLS}
    tgt = c['tgt']; oh = F.one_hot(tgt.clamp(max=V - 1), V).float() * (tgt < V).float()[:, None]; cs = torch.cumsum(oh, 0)
    first = torch.cumsum(lens, 0) - lens; csx = torch.cat([torch.zeros(1, V, device=S.device), cs], 0)
    bag = cs - oh - csx[first][owner]
    X = feats(dm, c, bag)
    b4 = torch.stack([c['b0'], c['b1'], c['b2'], c['b3']], 1)
    mask = step_mask(*bm, c['T'], sc[owner], b4)
    return X, owner, Z, mask, tgt, c['T']

def run_train(net, data, voc, steps, B, dev, lr0=1e-3, seed=0, log=None, val=None, val_every=0, wd=1e-5, tmax=None):
    """cosine schedule over `steps`; returns history. val: callable(net)->dict."""
    dm = net.dm; V = voc.V; NT = voc.NT; bm = make_masks(voc, dev); rng = np.random.RandomState(seed)
    dec = [p for n, p in net.named_parameters() if p.ndim == 2]; oth = [p for n, p in net.named_parameters() if p.ndim != 2]
    opt = torch.optim.AdamW([{'params': dec, 'weight_decay': wd}, {'params': oth, 'weight_decay': 0.0}], lr=lr0, betas=(0.9, 0.999), eps=1e-8)
    hist = []; t0 = time.time(); perm = rng.permutation(data.N); pp = 0; L1 = []; A1 = []
    net.train()
    for it in range(steps):
        if pp + B > len(perm): perm = rng.permutation(data.N); pp = 0
        ids = perm[pp:pp + B]; pp += B
        batch = data.batch(ids, rng, dev, bm, V, NT)
        X, owner, Z, mask, tgt, Tt = build_inputs(net, dm, batch, bm, V, NT)
        lr = lr0 * (0.5 * (1 + math.cos(math.pi * it / steps))) + 5e-5
        for g in opt.param_groups: g['lr'] = lr
        P = net.zproj(Z)[owner]
        if net.hascall and len(batch) > 5 and batch[5] is not None: lg = net.forward_full(X, P, mask, owner, batch[5], batch[6], Tt)
        else: lg = net(X, P, mask)
        okm = (lg.gather(1, tgt[:, None]).squeeze(1) > -1e8).float(); loss = (F.cross_entropy(lg, tgt, reduction='none') * okm).sum() / okm.sum().clamp(min=1)
        opt.zero_grad(set_to_none=True); loss.backward(); opt.step()
        L1.append(loss.item()); A1.append((lg.argmax(1) == tgt).float().mean().item()); NBAD = globals().get('NBAD', 0) + int((okm == 0).sum().item()); globals()['NBAD'] = NBAD
        if (it + 1) % 100 == 0:
            msg = 'it %d/%d loss %.3f acc %.3f %.0fs' % (it + 1, steps, np.mean(L1[-100:]), np.mean(A1[-100:]), time.time() - t0)
            print(msg, flush=True)
            if log: log.write(msg + '\n'); log.flush()
        if val and val_every and (it + 1) % val_every == 0:
            net.eval(); r = val(net); net.train(); r['it'] = it + 1; hist.append(r); print('VAL', r, flush=True)
    return hist, time.time() - t0

def save(net, path, extra=None):
    torch.save({'sd': net.state_dict(), 'H': net.H, 'layers': net.layers, 'Dz': net.dm.Dz, 'call': net.hascall, 'extra': extra or {}}, path)

def load(path, voc, dev='cpu'):
    ck = torch.load(path, map_location=dev, weights_only=False); dm = Dims(voc, ck['Dz']); net = TNet(dm, ck['H'], ck['layers'], call=ck.get('call', False)).to(dev); net.load_state_dict(ck['sd']); net.eval(); return net

def from_numpy(npz, voc, H, Dz):
    dm = Dims(voc, Dz); net = TNet(dm, H, 2); d = np.load(npz)
    with torch.no_grad():
        net.Wn.weight.copy_(torch.from_numpy(d['Wn'].T.copy())); net.Wz.weight.copy_(torch.from_numpy(d['Wz'].T.copy())); net.b1.copy_(torch.from_numpy(d['b1']))
        net.W2.weight.copy_(torch.from_numpy(d['W2'].T.copy())); net.W2.bias.copy_(torch.from_numpy(d['b2'])); net.W3.weight.copy_(torch.from_numpy(d['W3'].T.copy())); net.W3.bias.copy_(torch.from_numpy(d['b3']))
    net.eval(); return net

class NPAdapter:
    """numpy-facing wrapper so gen.Sampler / dec.Realiser can use a torch net: .dm, .p['Wz'] (Dz,H), .forward_from(X,P,idx,mask)"""
    def __init__(self, net, dev='cpu'):
        self.net = net.to(dev).eval(); self.dm = net.dm; self.dev = dev; self.p = {'Wz': net.Wz.weight.detach().cpu().numpy().T.copy()}
    @torch.no_grad()
    def forward_from(self, X, P, idx, mask, train=False, rng=None):
        Xt = torch.from_numpy(X).to(self.dev); Pt = torch.from_numpy(np.ascontiguousarray(P[idx])).to(self.dev); mt = torch.from_numpy(mask).to(self.dev)
        return self.net(Xt, Pt, mt).cpu().numpy(), None


class DataC(Data):
    """Data with callee context: ci.npy (N,KC) int32 index into ZC.npy (M,Dz) f16 (-1 none), cret.npy (N,KC) int16 return type id (NT none)."""
    def __init__(self, d, voc, **kw):
        super().__init__(d, voc, **kw)
        self.ci = np.load(d + '/ci.npy'); self.cret = np.load(d + '/cret.npy'); self.ZC = np.load(d + '/ZC.npy'); self.NT = voc.NT
    def batch(self, ids, rng, dev, base_masks, V, NT):
        b = super().batch(ids, rng, dev, base_masks, V, NT)
        sid = np.sort(self.pool[ids]); ci = self.ci[sid]; CZ = np.where((ci >= 0)[:, :, None], self.ZC[np.maximum(ci, 0)], 0).astype(np.float32)
        return b + (torch.from_numpy(CZ).to(dev), torch.from_numpy(self.cret[sid].astype(np.int64)).to(dev))

class Mix:
    """several Data sources as one: items are drawn from the concatenation of their pools"""
    def __init__(self, srcs):
        self.srcs = srcs; self.sizes = [len(s.pool) for s in srcs]; self.cum = np.cumsum([0] + self.sizes); self.N = int(self.cum[-1])
    def batch(self, ids, rng, dev, bm, V, NT):
        ids = np.sort(ids); parts = []
        for k, s in enumerate(self.srcs):
            loc = ids[(ids >= self.cum[k]) & (ids < self.cum[k + 1])] - self.cum[k]
            if len(loc): parts.append(s.batch(loc, rng, dev, bm, V, NT))
        S = torch.cat([p[0] for p in parts]); Z = torch.cat([p[2] for p in parts]); sc = torch.cat([p[3] for p in parts]); lens = torch.cat([p[4] for p in parts])
        owner = torch.cat([p[1] + sum(len(q[2]) for q in parts[:i]) for i, p in enumerate(parts)])
        if any(len(p) > 5 for p in parts):
            KCc = [p for p in parts if len(p) > 5][0][5].shape[1:]
            CZ = torch.cat([p[5] if len(p) > 5 else torch.zeros((len(p[2]),) + tuple(KCc), device=dev) for p in parts])
            cr = torch.cat([p[6] if len(p) > 5 else torch.full((len(p[2]), KCc[0]), NT, dtype=torch.long, device=dev) for p in parts])
            return S, owner, Z, sc, lens, CZ, cr
        return S, owner, Z, sc, lens

@torch.no_grad()
def eval_tf(net, data, voc, dev, buckets=None, bs=200):
    """teacher-forced loss / token accuracy over all items of `data` (Z index 0). by bucket if given."""
    net.eval(); bm = make_masks(voc, dev); dm = net.dm; V = voc.V; NT = voc.NT; rng = np.random.RandomState(0)
    L = []; A = []; Bk = []
    for a in range(0, len(data.pool), bs):
        ids = np.arange(a, min(a + bs, len(data.pool)))
        ids_s = np.sort(data.pool[ids]); lens = data.off[ids_s + 1] - data.off[ids_s]
        S, owner, Z, sc, ln = data.batch(ids, rng, dev, bm, V, NT)
        Z = torch.from_numpy(np.stack([data.Z[i, 0] for i in ids_s]).astype(np.float32)).to(dev)
        X, owner, Z, mask, tgt, Tt = build_inputs(net, dm, (S, owner, Z, sc, ln), bm, V, NT)
        lg = net(X, net.zproj(Z)[owner], mask); l = F.cross_entropy(lg, tgt, reduction='none')
        L.append(l.cpu().numpy()); A.append((lg.argmax(1) == tgt).float().cpu().numpy())
        if buckets is not None: Bk.append(np.repeat(buckets[ids_s], lens))
    L = np.concatenate(L); A = np.concatenate(A); out = {'loss': float(L.mean()), 'acc': float(A.mean())}
    if buckets is not None:
        Bk = np.concatenate(Bk)
        for b in range(4): out['loss_b%d' % b] = float(L[Bk == b].mean()); out['acc_b%d' % b] = float(A[Bk == b].mean())
    net.train(); return out
