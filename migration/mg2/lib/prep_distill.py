"""prep_distill.py (G2): cl122 rescue pairs (hand-pool successes logged by E122) -> training items. TRAIN PROJECTS ONLY.
The 58 layer projects are listed in loop order; the whole-project test uses every 5th (index % 5 == 0) = 12 projects. Pairs of those 12 are NOT used.
usage: python prep_distill.py out_dir [cl122.jsonl]"""
import sys, os, json, pickle, random, warnings
import numpy as np
import m16lib as L
from common import *
import prep2 as P2
warnings.filterwarnings('ignore')
out = sys.argv[1]; src = sys.argv[2] if len(sys.argv) > 2 else (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/model/innov/e120/out/cl122.jsonl')
os.makedirs(out, exist_ok=True)
voc = load_vocab(); P2.voc = voc; NT = voc.NT
held = pickle.load(open(DATA + '/held.pkl', 'rb'))['held']; hkeys = set(); hskel = set()
for r in held:
    hkeys.add(P2.tree_key(r['scope'], r['out'], r['tree']))
    if len(r['steps']) >= 8: hskel.add(P2.skel(r['tree']))
K = 4; rnd = random.Random(3)
A = []; SC = []; Z = []; seen = set(); st = dict(proj=0, eval_proj_skipped_pairs=0, pairs=0, call=0, short=0, parsefail=0, dup=0, held=0, kept=0)
pi = -1
def add(tab, e):
    st['pairs'] += 1
    if '"call"' in json.dumps(e): st['call'] += 1; return
    if len(tab['cases']) < 4: st['short'] += 1; return
    try:
        types = tab['types']; names = tab['names']; outT = tab['ty']
        for t in types: L.reg(t)
        L.reg(outT)
        scope = list(zip(names, types))
        if len(scope) > 6 or any(L.tk(t) not in voc.tid for t in types) or L.tk(outT) not in voc.tid: st['parsefail'] += 1; return
        ctx = {a: L.tk(t) for a, t in scope}
        tree = L.parse(e, ctx, [], [a for a, _ in scope]); arr, sc = P2.steps_arr(tree, scope, outT)
        key = P2.tree_key(scope, outT, tree)
        if key in seen: st['dup'] += 1; return
        if key in hkeys or (len(arr) >= 8 and P2.skel(tree) in hskel): st['held'] += 1; return
        rows = [([L.dec(x) for x in c['in']], L.dec(c['out'])) for c in tab['cases']]
        zs = [np.clip(np.nan_to_num(L.encode_spec(voc, scope, outT, [], rnd.sample(rows, min(6, len(rows)))), nan=0.0, posinf=1.0, neginf=-1.0), -60000, 60000).astype(np.float16) for _ in range(K)]
    except Exception as ex:
        st['parsefail'] += 1; return
    seen.add(key); A.append(arr); SC.append(sc); Z.append(np.stack(zs)); st['kept'] += 1
for l in open(src, encoding='utf8'):
    if not l.strip(): continue
    x = json.loads(l); k = x['k']
    if k == 'proj': pi += 1; st['proj'] += 1; continue
    if pi % 5 == 0:
        if k in ('leaf_pool', 'cut_pool'): st['eval_proj_skipped_pairs'] += 1
        continue
    if k == 'leaf_pool': add(x['tab'], x['expr'])
    elif k == 'cut_pool':
        for kid in x['kids']: add(kid['tab'], kid['expr'])
off = np.concatenate([[0], np.cumsum([len(a) for a in A])]).astype(np.int64)
np.save(out + '/steps.npy', np.concatenate(A)); np.save(out + '/off.npy', off); np.save(out + '/scope.npy', np.stack(SC)); np.save(out + '/Z.npy', np.stack(Z))
np.save(out + '/src.npy', np.full(len(A), 7, np.int8)); np.save(out + '/size.npy', np.array([len(a) for a in A]))
json.dump(st, open(out + '/meta.json', 'w')); print(st)
