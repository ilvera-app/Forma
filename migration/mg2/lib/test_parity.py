"""A1: torch port vs numpy net_B on the same steps (features, masks, logits)."""
import pickle, json, sys, numpy as np, torch
import m16lib as L
from common import *
from net import *
import tnet as T
voc = load_vocab(); meta = json.load(open(DATA + '/net_B.npz.json'))
dm = Dims(voc, meta['Dz']); npnet = Net(dm, meta['H']); npnet.load(DATA + '/net_B.npz')
d = pickle.load(open('../../model/m16b/out/train_AB.pkl', 'rb')); items = d['train'][:900]; Z = np.nan_to_num(d['ZB'][:900].astype(np.float32))
tn = T.from_numpy(DATA + '/net_B.npz', voc, meta['H'], meta['Dz'])
data = T.Data(DATA + '/real90k', voc, mmap=False)
ids = np.arange(900); rng = np.random.RandomState(0)
bm = T.make_masks(voc, 'cpu')
S, owner, Zb, sc, lens = data.batch(ids, rng, 'cpu', bm, voc.V, voc.NT)
X, owner, Zb, mask, tgt = T.build_inputs(tn, dm, (S, owner, Zb, sc, lens), bm, voc.V, voc.NT)
# numpy side for the same steps
Xn = []; Mn = []; Tn = []
for i, r in enumerate(items):
    scope_keys = [L.tk(t) for _, t in r['scope']]; oh = np.zeros(voc.V, np.float32)
    steps = r['steps']
    for j, s in enumerate(steps):
        bag = oh.copy()
        b = [voc.tid[x] for x in s['bound'][:3]] + [voc.NT] * 3
        Xn.append(node_features(dm, np.array([s['parent']]), np.array([s['gp']]), np.array([s['sib']]), np.array([s['slot']]), np.array([voc.tid[s['T']]]), np.array([s['depth']]), np.array([b[0]]), np.array([b[1]]), np.array([b[2]]), np.array([s['pend']]), np.array([j]), bag[None])[0])
        Mn.append(voc.mask(s['T'], scope_keys, s['bound'])); Tn.append(s['target']); oh[s['target']] += 1
Xn = np.stack(Xn); Mn = np.stack(Mn); Tn = np.array(Tn)
print('steps', len(Tn), X.shape)
print('feature max diff', float(np.abs(Xn - X.numpy()).max()), 'mask equal', bool((Mn == mask.numpy()).all()), 'tgt equal', bool((Tn == tgt.numpy()).all()))
# Z: use the same Z rows as numpy items (choice index differs): force Z row 0
Zr = torch.from_numpy(Z[:, 0]); P = tn.zproj(Zr)[owner]
with torch.no_grad(): lt = tn(X, P, mask).numpy()
Pn = Zr.numpy() @ npnet.p['Wz']; ln, _ = npnet.forward_from(Xn, Pn, owner.numpy(), Mn)
m = Mn
print('logit max abs diff (legal tokens)', float(np.abs(np.where(m, lt, 0) - np.where(m, ln, 0)).max()))
print('argmax equal', float((lt.argmax(1) == ln.argmax(1)).mean()))
