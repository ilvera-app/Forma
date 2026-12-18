"""m2train.py (MG2): warm-start the F1 net (big_kl1_aug, V=524) into the MG2 vocabulary (V=713: new tokens appended) and train with the F1 anti-forgetting recipe
(old items replayed + --kl LwF on old tokens of old items + --zaug). Old step arrays are remapped on the fly (NONE 524 -> 713).
usage: python m2train.py --out PATH.pt --new DIR1,DIR2 [--steps N --B 96 --p_old 0.5 --kl 1.0 --zaug 0.5 --lr 5e-4 --init warm|scratch]"""
import os, sys, json, time, math, argparse
W2 = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/w2')
os.environ.setdefault('OMP_NUM_THREADS', '2'); os.environ['W2_VOCAB'] = W2 + '/data/vocab/vocab_w2.json'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, torch, torch.nn.functional as F
from common import *
import tnet2 as T
from net import Dims
ap = argparse.ArgumentParser()
ap.add_argument('--out', required=True); ap.add_argument('--new', required=True); ap.add_argument('--steps', type=int, default=4000); ap.add_argument('--B', type=int, default=96)
ap.add_argument('--lr', type=float, default=5e-4); ap.add_argument('--p_old', type=float, default=0.45); ap.add_argument('--p_w2', type=float, default=0.15); ap.add_argument('--kl', type=float, default=1.0); ap.add_argument('--zaug', type=float, default=0.5)
ap.add_argument('--init', default='warm'); ap.add_argument('--seed', type=int, default=0); ap.add_argument('--hold', type=int, default=400); ap.add_argument('--base', default=(__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/f1/runs/big_kl1_aug.pt'))
a = ap.parse_args()
idle(); torch.set_num_threads(2); torch.manual_seed(a.seed)
voc = load_vocab(); V = voc.V; NT = voc.NT; VO = voc.nold; assert VO == 524, VO
dev = 'cpu'; D = W2 + '/data2'; P = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/gpu2/data/pools')
voc.cursig = 'ALL'                              # base masks: every SELF token legal for its result type (training only)

class RemapMix:
    """wrap an OLD source: step arrays store NONE as 524; the MG2 vocabulary has NONE = V"""
    def __init__(self, src): self.src = src; self.pool = src.pool; self.NF = src.NF; self.Dz = src.Dz; self.off = src.off; self.Z = src.Z
    def batch(self, ids, rng, dev, bm, V_, NT_):
        b = self.src.batch(ids, rng, dev, bm, V_, NT_); S = b[0]
        c = S[:, :3]; c[c == VO] = V
        return b
def DC(p, **kw): return (T.DataC if os.path.exists(p + '/ci.npy') else T.Data)(p, voc, **kw)
HOLD = a.hold
def mkold(name, pool): return RemapMix(DC(D + '/' + name, pool=np.load(pool)))
old = [mkold('old_real2', P + '/mix_real2_D3.npy'), mkold('old_realcall', P + '/mix_realcall_D3.npy'), mkold('old_g2a', P + '/mix_g2a_D3.npy'), mkold('old_g2b', P + '/mix_g2b_D3.npy')]
w2new = []
for nm in ['syn1', 'syn_all2', 'syn_w2a']:
    d0 = DC(D + '/' + nm); base = np.arange(d0.NF)[:-HOLD]; w2new.append(RemapMix(DC(D + '/' + nm, pool=base)))
new = []; newval = []
for d in a.new.split(','):
    d0 = DC(d); base = np.random.RandomState(7).permutation(d0.NF)
    new.append(DC(d, pool=base[:-HOLD])); newval.append(DC(d, pool=base[-HOLD:]))
mixall = T.Mix(old + w2new + new); No = sum(len(s.pool) for s in old); Nw = sum(len(s.pool) for s in w2new); Nn = mixall.N - No - Nw
print('old items', No, 'w2 new items', Nw, 'mg2 items', Nn, flush=True)
dz = old[0].Dz; dm = T.Dims(voc, dz)
class _V: pass
vo = _V(); vo.V = VO; vo.NT = NT; dmo = Dims(vo, dz)
net = T.TNet(dm, 768, 3, call=True).to(dev)
teacher = T.TNet(dmo, 768, 3, call=True); ck = torch.load(a.base, map_location='cpu', weights_only=False); teacher.load_state_dict(ck['sd']); teacher.eval()
for p in teacher.parameters(): p.requires_grad_(False)

def colmap():
    """old Wn column -> new Wn column"""
    m = []
    for blk in range(3):
        for j in range(VO): m.append(blk * (V + 1) + j)
        m.append(blk * (V + 1) + V)                 # NONE
    m += [dm.o_T + i for i in range(dmo.o_bag - dmo.o_T)]
    m += [dm.o_bag + j for j in range(VO)]
    assert len(m) == dmo.Dn, (len(m), dmo.Dn); return np.array(m)
if a.init == 'warm':
    sd = ck['sd']; nsd = net.state_dict(); cm = torch.from_numpy(colmap())
    for k, v in sd.items():
        if k == 'Wn.weight': nsd[k][:, cm] = v
        elif k == 'W3.weight': nsd[k][:VO] = v
        elif k == 'W3.bias': nsd[k][:VO] = v
        else: nsd[k].copy_(v)
    with torch.no_grad(): nsd['W3.bias'][VO:] = -2.0; nsd['W3.weight'][VO:] = torch.randn(V - VO, 768) * 0.02
    net.load_state_dict(nsd); print('warm start from', a.base, flush=True)
om = torch.tensor(voc.oldmask, dtype=torch.bool)
bm = T.make_masks(voc, dev); rng = np.random.RandomState(a.seed)
held = T.Data(D + '/heldval', voc, mmap=False); hb = np.load(D + '/heldval/bucket.npy')
dec = [p for n, p in net.named_parameters() if p.ndim == 2]; oth = [p for n, p in net.named_parameters() if p.ndim != 2]
opt = torch.optim.AdamW([{'params': dec, 'weight_decay': 1e-5}, {'params': oth, 'weight_decay': 0.0}], lr=a.lr)

def logits(net_, batch, X, owner, Z, mask, Tt):
    P_ = net_.zproj(Z)[owner]
    if len(batch) > 5 and batch[5] is not None: return net_.forward_full(X, P_, mask, owner, batch[5], batch[6], Tt)
    return net_(X, P_, mask)
def teacher_logits(batch, c_cols, bag, owner, Z, mask, Tt):
    """same step rows, OLD feature layout: NONE V->VO, bag[:, :VO]"""
    S = batch[0]; c = {k: S[:, T.CI[k]].clone() for k in T.COLS}
    for k in ('par', 'gp', 'sib'): c[k][c[k] == V] = VO
    Xo = T.feats(dmo, c, bag[:, :VO])
    mk = mask[:, :VO]
    P_ = teacher.zproj(Z)[owner]
    if len(batch) > 5 and batch[5] is not None: return teacher.forward_full(Xo, P_, mk, owner, batch[5], batch[6], Tt)
    return teacher(Xo, P_, mk)
nold_items = int(round(a.B * a.p_old)); nw2 = int(round(a.B * a.p_w2)); log = open(a.out + '.log', 'w'); t0 = time.time(); L1 = []; A1 = []; K1 = []
net.train()
for it in range(a.steps):
    ids = np.concatenate([rng.randint(0, No, nold_items), No + rng.randint(0, Nw, nw2), No + Nw + rng.randint(0, Nn, a.B - nold_items - nw2)])
    batch = mixall.batch(ids, rng, dev, bm, V, voc.NT)
    n_old_b = int((ids < No).sum())
    if a.zaug > 0 and 0 < n_old_b < a.B:
        Zb = batch[2].clone(); n_new_b = Zb.shape[0] - n_old_b
        pick = torch.from_numpy(rng.rand(n_old_b) < a.zaug); don = n_old_b + torch.from_numpy(rng.randint(0, n_new_b, n_old_b))
        Zo = Zb[:n_old_b]; Zo[pick, 1431:] = Zb[don[pick], 1431:]; Zb[:n_old_b] = Zo; batch = (batch[0], batch[1], Zb) + tuple(batch[3:])
    X, owner, Z, mask, tgt, Tt = T.build_inputs(net, dm, batch, bm, V, voc.NT)
    lr = a.lr * (0.5 * (1 + math.cos(math.pi * it / a.steps))) + 5e-6
    for g in opt.param_groups: g['lr'] = lr
    lg = logits(net, batch, X, owner, Z, mask, Tt)
    okm = (lg.gather(1, tgt[:, None]).squeeze(1) > -1e8).float(); ce = (F.cross_entropy(lg, tgt, reduction='none') * okm).sum() / okm.sum().clamp(min=1)
    loss = ce
    if a.kl > 0 and n_old_b > 0:
        orow = owner < n_old_b
        with torch.no_grad():
            bag = X[:, dm.o_bag:dm.o_bag + V]
            bag = bag * 2.0       # undo /2 ; clamp(max=3) already applied: teacher feats re-apply min(.,3)/2
            lt = teacher_logits(batch, None, bag, owner, Z, mask & om[None], Tt)
        full = torch.full((lg.shape[0], lg.shape[1]), -1e9)
        full[:, :VO] = lt[:, :VO]; full[:, V:] = lt[:, VO:]
        ls = lg.masked_fill(~torch.cat([om, torch.ones(lg.shape[1] - V, dtype=torch.bool)])[None], -1e9)
        lt2 = full[orow]; ls2 = ls[orow]
        pt = F.softmax(lt2, 1); kl = (pt * (F.log_softmax(lt2, 1) - F.log_softmax(ls2, 1))).sum(1).mean()
        loss = loss + a.kl * kl; K1.append(kl.item())
    opt.zero_grad(set_to_none=True); loss.backward(); opt.step()
    L1.append(ce.item()); A1.append((lg.argmax(1) == tgt).float().mean().item())
    if (it + 1) % 100 == 0:
        msg = 'it %d/%d ce %.3f acc %.3f kl %.4f %.0fs' % (it + 1, a.steps, np.mean(L1[-100:]), np.mean(A1[-100:]), np.mean(K1[-100:]) if K1 else 0, time.time() - t0)
        print(msg, flush=True); log.write(msg + '\n'); log.flush()
net.eval(); fin = {'train_secs': time.time() - t0, 'args': vars(a), 'params': net.nparams()}
import tfproxy_mg2 as TP
fin['old_tf'] = TP.evalold(net, voc, held, hb, remap=True)
nv = {}
for nm, d in zip(a.new.split(','), newval):
    r = TP.evalold(net, voc, d, np.zeros(d.NF, int), restrict=False); nv[os.path.basename(nm)] = {'acc': r['acc'], 'loss': r['loss'], 'item': r['item']}
fin['new_tf'] = nv
print('FINAL', json.dumps(fin), flush=True); log.write('FINAL ' + json.dumps(fin) + '\n'); log.close()
json.dump(fin, open(a.out + '.json', 'w')); T.save(net, a.out, fin)
