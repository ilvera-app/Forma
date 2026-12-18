"""eval_held.py: held-out SAMPLING-LOOP score (same loop as M16b/M16c gen.py) for a numpy net (.npz) or a torch net (.pt).
usage: python eval_held.py <net.npz|net.pt> <out.jsonl> [per_bucket=60] [K=96] [R=4] [temp=1.0]
Items = first `per_bucket` items of each size bucket of the fixed M16 eval order (bucket 0..3 = size <=4, 5-7, 8-12, 13-20)."""
import sys, os, json, random, time, pickle
import numpy as np
from common import *
import m16lib as L
from net import Dims, Net
from gen import Sampler, Checker, run_item, eval_set, _Both
idle()
netp, outp = sys.argv[1], sys.argv[2]
PER = int(sys.argv[3]) if len(sys.argv) > 3 else 60; K = int(sys.argv[4]) if len(sys.argv) > 4 else 96; R = int(sys.argv[5]) if len(sys.argv) > 5 else 4
temp = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
voc = load_vocab()
def load_net(netp):
    if netp.endswith('.pt'):
        import torch; torch.set_num_threads(1)
        import tnet as T
        return T.NPAdapter(T.load(netp, voc))
    meta = json.load(open(netp + '.json')); dm = Dims(voc, meta['Dz']); net = Net(dm, meta['H']); net.load(netp); return net
if __name__ == '__main__':
    net = load_net(netp); S = Sampler(voc, net)
    held = pickle.load(open(DATA + '/held.pkl', 'rb'))['held']; allit = eval_set(held)
    # bucket of each eval item, fixed order index i (as in gen.py main: order shuffled with seed 77 -> we keep plain index order for stable seeds)
    def bk(it): s = it['size']; return 0 if s <= 4 else 1 if s <= 7 else 2 if s <= 12 else 3
    pick = []; cnt = [0] * 4
    order = list(range(len(allit))); random.Random(77).shuffle(order)
    for i in order:
        b = bk(allit[i])
        if cnt[b] < PER: cnt[b] += 1; pick.append(i)
    chk = Checker(); np_rng = np.random.RandomState(11); f = open(outp, 'w', encoding='utf8'); t0 = time.time()
    for n, i in enumerate(pick):
        it = allit[i]; random.seed(i); r = random.Random(1000 + i)
        res = run_item(it, voc, S, chk, 'B', K, R, temp, _Both(r, np_rng), ck=i)
        res.update(i=i, size=it['size'], bucket=bk(it), twin=it['twin'], loop=any(t in it['key'] for t in ['"map"', '"fold"', '"filter"']))
        f.write(json.dumps(res) + '\n'); f.flush()
        if n % 40 == 0: print(n, len(pick), '%.0fs' % (time.time() - t0), flush=True)
    chk.close()
    rs = [json.loads(l) for l in open(outp)]
    tot = {'n': len(rs), 'correct': sum(1 for r in rs if r['ok'] and not r['over']) / len(rs), 'secs': time.time() - t0}
    for b in range(4):
        x = [r for r in rs if r['bucket'] == b]; tot['b%d' % b] = (sum(1 for r in x if r['ok'] and not r['over']) / max(len(x), 1), len(x))
    print('SUMMARY', json.dumps(tot)); open(outp + '.sum.json', 'w').write(json.dumps(tot))
