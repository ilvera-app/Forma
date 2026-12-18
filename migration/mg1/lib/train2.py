"""train_t.py: train the torch decoder. usage:
python train_t.py --data real90k[:N],fact1m:N ... --H 512 --layers 2 --steps 3000 --B 96 --dev cpu --out runs/x.pt [--valitems 2000 (hold out first N of the first source)]"""
import argparse, json, os, sys, time
import numpy as np, torch
from common import *
import tnet2 as T
ap = argparse.ArgumentParser()
ap.add_argument('--data', required=True); ap.add_argument('--H', type=int, default=512); ap.add_argument('--layers', type=int, default=2)
ap.add_argument('--steps', type=int, default=1000); ap.add_argument('--B', type=int, default=96); ap.add_argument('--dev', default='cpu'); ap.add_argument('--out', required=True)
ap.add_argument('--valitems', type=int, default=0); ap.add_argument('--lr', type=float, default=1e-3); ap.add_argument('--seed', type=int, default=0); ap.add_argument('--threads', type=int, default=2)
ap.add_argument('--init', default=''); ap.add_argument('--call', type=int, default=0); ap.add_argument('--srcfilter', default=''); ap.add_argument('--valevery', type=int, default=0); ap.add_argument('--root', default=DATA)
a = ap.parse_args()
idle(); torch.set_num_threads(a.threads); torch.manual_seed(a.seed)
voc = load_vocab(); dev = a.dev
srcs = []; first = True; valdata = None
for spec in a.data.split(','):
    pf = None; rep = 1
    if '|' in spec:
        spec, pf = spec.split('|', 1)
        if '*' in pf: pf, rep = pf.split('*'); rep = int(rep)
    name, n = (spec, "") if (pf or ":/" in spec) else (spec.partition(":")[0], spec.partition(":")[2]); path = name if os.path.isabs(name) else os.path.join(a.root, name)
    DC = lambda p, **kw: (T.DataC if os.path.exists(p + '/ci.npy') else T.Data)(p, voc, **kw)
    d = DC(path)
    if pf:
        pl = np.load(pf if os.path.isabs(pf) else os.path.join(a.root, pf)); pl = np.concatenate([pl] * rep)
        d = DC(path, pool=pl); srcs.append(d); first = False; continue
    if first and a.valitems:
        valdata = T.Data(path, voc, pool=np.arange(a.valitems)); d = T.Data(path, voc, pool=np.arange(a.valitems, d.N), maxn=int(n) if n else None)
    elif a.srcfilter:
        sr = np.load(path + '/src.npy'); keep = np.where(np.isin(sr, [int(x) for x in a.srcfilter.split('+')]))[0]; d = T.Data(path, voc, pool=keep)
    elif n: d = T.Data(path, voc, maxn=int(n))
    srcs.append(d); first = False
data = srcs[0] if len(srcs) == 1 else T.Mix(srcs)
dz = srcs[0].Dz; assert all(s.Dz == dz for s in srcs); dm = T.Dims(voc, dz)
net = T.TNet(dm, a.H, a.layers, call=bool(a.call)).to(dev)
if a.init:
    ck = torch.load(a.init, map_location='cpu', weights_only=False); net.load_state_dict(ck['sd']); print('warm start from', a.init, flush=True)
print('params', net.nparams(), 'items', data.N, flush=True)
held = T.Data(os.path.join(DATA, 'heldval'), voc, mmap=False); hb = np.load(os.path.join(DATA, 'heldval', 'bucket.npy'))
def val(n):
    r = {'held': T.eval_tf(n, held, voc, dev, hb)}
    if valdata is not None: r['val'] = T.eval_tf(n, valdata, voc, dev)
    return r
os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
log = open(a.out + '.log', 'w')
hist, secs = T.run_train(net, data, voc, a.steps, a.B, dev, lr0=a.lr, seed=a.seed, log=log, val=val, val_every=a.valevery)
fin = val(net); fin['train_secs'] = secs; fin['params'] = net.nparams(); fin['steps'] = a.steps; fin['B'] = a.B; fin['H'] = a.H; fin['layers'] = a.layers; fin['items'] = int(data.N)
print('FINAL', json.dumps(fin), flush=True); log.write('FINAL ' + json.dumps(fin) + '\n'); log.close()
json.dump({'final': fin, 'hist': hist}, open(a.out + '.json', 'w'))
T.save(net, a.out, fin)
