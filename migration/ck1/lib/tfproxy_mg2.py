"""teacher-forced eval (token acc, loss, whole-item greedy exact) on a Data set; remap=True for OLD-format held arrays (NONE 524 -> V)."""
import os, sys, json
import numpy as np, torch, torch.nn.functional as F
from common import *
import tnet2 as T
def evalold(net, voc, held, hb, dev='cpu', bs=200, restrict=True, remap=False):
    net.eval(); voc.cursig = 'ALL'; bm = T.make_masks(voc, dev); dm = net.dm; V = voc.V; NT = voc.NT; rng = np.random.RandomState(0)
    om = torch.tensor(voc.oldmask, dtype=torch.bool)
    A = []; Lo = []; Bk = []; IT = []; IB = []
    with torch.no_grad():
        for a in range(0, len(held.pool), bs):
            ids = np.arange(a, min(a + bs, len(held.pool))); ids_s = np.sort(held.pool[ids]); lens = held.off[ids_s + 1] - held.off[ids_s]
            S, owner, Z, sc, ln = held.batch(ids, rng, dev, bm, V, NT)
            if remap: c = S[:, :3]; c[c == voc.nold] = V
            Z = torch.from_numpy(np.stack([held.Z[i, 0] for i in ids_s]).astype(np.float32)).to(dev)
            X, owner, Z, mask, tgt, Tt = T.build_inputs(net, dm, (S, owner, Z, sc, ln), bm, V, NT)
            if restrict: mask = mask & om[None]
            lg = net(X, net.zproj(Z)[owner], mask); l = F.cross_entropy(lg, tgt, reduction='none'); c = (lg.argmax(1) == tgt).float(); okr = (lg.gather(1, tgt[:, None]).squeeze(1) > -1e8).float(); l = l * okr; c = c * okr
            A.append(c.numpy()); Lo.append(l.numpy()); Bk.append(np.repeat(hb[ids_s], lens))
            ok = np.minimum.reduceat(c.numpy(), np.cumsum(lens) - lens); IT.append(ok); IB.append(hb[ids_s])
    A = np.concatenate(A); Lo = np.concatenate(Lo); Bk = np.concatenate(Bk); IT = np.concatenate(IT); IB = np.concatenate(IB)
    r = {'acc': float(A.mean()), 'loss': float(Lo.mean()), 'item': float(IT.mean())}
    for b in range(4):
        if (IB == b).any(): r['item_b%d' % b] = float(IT[IB == b].mean()); r['acc_b%d' % b] = float(A[Bk == b].mean())
    return r
