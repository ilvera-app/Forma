import sys, numpy as np, torch, torch.nn.functional as F
from common import *
import tnet2 as T
torch.set_num_threads(2)
voc = load_vocab(); V = voc.V; NT = voc.NT
for nm in ['realcall', 'g2a', 'real2']:
    d = T.DataC((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/gpu2/data/') + nm, voc) if nm != 'real2' else T.Data((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/gpu2/data/real2'), voc)
    dm = T.Dims(voc, d.Dz); net = T.TNet(dm, 64, 2, call=True); bm = T.make_masks(voc, 'cpu'); rng = np.random.RandomState(0)
    ids = np.arange(0, 3000, 7)[:400]
    b = d.batch(ids, rng, 'cpu', bm, V, NT)
    X, owner, Z, mask, tgt, Tt = T.build_inputs(net, dm, b, bm, V, NT)
    net.eval()
    with torch.no_grad():
        P = net.zproj(Z)[owner]
        lg = net.forward_full(X, P, mask, owner, b[5], b[6], Tt) if len(b) > 5 else net(X, P, mask)
        l = F.cross_entropy(lg, tgt, reduction='none')
    bad = (l > 100).nonzero().flatten(); print(nm, 'steps', len(tgt), 'bad', len(bad), 'call tgts', int((tgt >= V).sum()))
    for j in bad[:5].tolist():
        t = int(tgt[j]); print('  step', j, 'tgt', t, 'T', int(Tt[j]), voc.types[int(Tt[j])] if t >= V else voc.toks[t], 'owner', int(owner[j]), 'cret', b[6][owner[j]].tolist()[:6] if len(b) > 5 else '', 'mask ok', bool(mask[j, t]) if t < V else '')
