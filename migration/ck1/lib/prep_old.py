"""convert the old real train items (m16b train_AB.pkl: steps + ZB) into the new array format -> gpu/data/real90k/; and build held-out validation arrays."""
import pickle, sys, os, json, random
import numpy as np
import m16lib as L
from common import *
from tnet import COLS
def item_arrays(r, voc):
    NT = voc.NT; rows = []
    for j, s in enumerate(r['steps']):
        b = [voc.tid[x] for x in s['bound'][:4]] + [NT] * 4
        rows.append([s['parent'], s['gp'], s['sib'], s['slot'], voc.tid[s['T']], s['depth'], b[0], b[1], b[2], b[3], s['pend'], j, s['target']])
    sc = [voc.tid[L.tk(t)] for _, t in r['scope']][:6]; sc += [NT] * (6 - len(sc))
    return np.array(rows, np.int16), np.array(sc, np.int16)
def write(out, items, Z, voc):
    os.makedirs(out, exist_ok=True); A = []; off = [0]; SC = []
    for r in items:
        a, sc = item_arrays(r, voc); A.append(a); off.append(off[-1] + len(a)); SC.append(sc)
    np.save(out + '/steps.npy', np.concatenate(A)); np.save(out + '/off.npy', np.array(off, np.int64)); np.save(out + '/scope.npy', np.stack(SC)); np.save(out + '/Z.npy', Z.astype(np.float16))
if __name__ == '__main__':
    voc = load_vocab()
    d = pickle.load(open(sys.argv[1], 'rb')); items = d['train']; Z = d['ZB']; Z = np.nan_to_num(Z.astype(np.float32), nan=0.0, posinf=1.0, neginf=-1.0)
    print(len(items), Z.shape, flush=True)
    write(os.path.join(DATA, 'real90k'), items, Z, voc)
    # held-out eval set: val arrays with a fixed Z (8 visible rows, tables only)
    from gen import eval_set
    held = pickle.load(open(DATA + '/held.pkl', 'rb'))['held']; ev = eval_set(held); print('eval items', len(ev))
    Zs = []; its = []; bk = []
    for i, it in enumerate(ev):
        rr = random.Random(500 + i); n = len(it['rows']); sel = rr.sample(range(n), min(8, n))
        vis = [([L.dec(x) for x in it['rows'][k]['in']], L.dec(it['rows'][k]['out'])) for k in sel]
        Zs.append(L.encode_spec(voc, it['scope'], it['out'], [], vis)); s = it['size']; bk.append(0 if s <= 4 else 1 if s <= 7 else 2 if s <= 12 else 3)
    Zs = np.stack(Zs)[:, None, :]
    write(os.path.join(DATA, 'heldval'), ev, Zs, voc); np.save(os.path.join(DATA, 'heldval', 'bucket.npy'), np.array(bk))
    print('done')
