"""prep_w1.py OUTDIR kind in1.pkl [in2.pkl ...] : items (scope [(name,key)], out key, tree, rows[wire]) -> training arrays (same layout as gpu2 prep2; K=2 views).
kind = syn (pkl of synth items) | real (jsonl of realise1 results; needs data_night items for rows)"""
import sys, os, json, random, pickle, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import m16lib as L
from common import *
import prep2 as P2
from sorts import *

def views(rows, scope, ok, voc, rnd):
    idx = list(range(len(rows))); out = []
    for nv in (rnd.randint(5, 8), rnd.randint(2, 5)):
        sel = rnd.sample(idx, min(nv, len(idx)))
        vis = [([L.dec(x) for x in rows[i]['in']], L.dec(rows[i]['out'])) for i in sorted(sel)]
        z = L.encode_spec(voc, scope, ok, [], vis)
        out.append(np.clip(np.nan_to_num(z, nan=0.0, posinf=1.0, neginf=-1.0), -60000, 60000).astype(np.float16))
    return out

def tup(n): return (n[0], [tup(c) for c in n[1]])

def main():
    out = sys.argv[1]; kind = sys.argv[2]; files = sys.argv[3:]; os.makedirs(out, exist_ok=True)
    voc = load_vocab(); P2.voc = voc; A = []; SC = []; Z = []; SRC = []; seen = set(); drop = {}
    items = []
    if kind == 'syn':
        for f in files: items += pickle.load(open(f, 'rb'))
        items = [dict(scope=it['scope'], out=it['out'], tree=tup(it['tree']), rows=it['rows'], src=1, id='syn%d' % i) for i, it in enumerate(items)]
    else:
        W1 = os.path.dirname(HERE); real = {}
        for fn in ('train', 'held'):
            for l in open(W1 + '/data/real0_%s.jsonl' % fn, encoding='utf8'):
                d = json.loads(l); real[d['id']] = d
        import realise1 as R1
        BAD = set(x['id'] for x in json.load(open(os.environ['RECHECK'])) if not x['ok']) if os.environ.get('RECHECK') else set()
        for f in files:
            for l in open(f, encoding='utf8'):
                r = json.loads(l)
                if r.get('status') != 'exact-checked' or r.get('const') or r['id'] in BAD: continue
                d = real[r['id']]
                if d['set'] != 'train': continue            # never train on held repos
                pi = R1.prep_item(d, voc)
                try:
                    ctx = {n: k for n, k in zip(pi['names'], pi['ks'])}
                    tree = L.parse(r['expr'], ctx, [], pi['names'])
                except Exception: drop['unparsable'] = drop.get('unparsable', 0) + 1; continue
                items.append(dict(scope=list(zip(pi['names'], pi['ks'])), out=pi['ok'], tree=tree, rows=pi['rows'][:40], src=2, id=r['id']))
    rnd = random.Random(5)
    for it in items:
        scope = it['scope']; ok = it['out']
        k = P2.tree_key(scope, ok, it['tree']) + '#' + str(len(it['rows'])) + '#' + str(zlib.crc32(json.dumps(it['rows'][:3], sort_keys=True).encode()))
        if k in seen: drop['dup'] = drop.get('dup', 0) + 1; continue
        seen.add(k)
        try:
            arr, sc = P2.steps_arr(it['tree'], scope, ok); zs = views(it['rows'], scope, ok, voc, rnd)
        except Exception as e: drop['err_' + type(e).__name__] = drop.get('err_' + type(e).__name__, 0) + 1; continue
        A.append(arr); SC.append(sc); Z.append(np.stack(zs)); SRC.append(it['src'])
    off = np.concatenate([[0], np.cumsum([len(a) for a in A])]).astype(np.int64)
    np.save(out + '/steps.npy', np.concatenate(A)); np.save(out + '/off.npy', off); np.save(out + '/scope.npy', np.stack(SC)); np.save(out + '/Z.npy', np.stack(Z))
    np.save(out + '/src.npy', np.array(SRC, np.int8)); np.save(out + '/size.npy', np.array([len(a) for a in A]))
    print('items', len(A), 'dropped', drop, 'Dz', np.stack(Z).shape)

if __name__ == '__main__': main()
