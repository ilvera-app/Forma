"""prep_real_call.py (G2): REAL items with project-function calls from d2 train layer graphs (copy of model/innov/e120/prep_call.py idea, but writes training arrays).
usage: python prep_real_call.py out_dir first_file n_files [graphs_per_file] [nocall_frac]
Items with a CALL token are all kept; items without call (but with callee candidates in scope) are kept with probability nocall_frac as negatives."""
import sys, os, json, pickle, time, random, re, warnings
import numpy as np
import calllib as CL
import m16lib as L
from common import *
import prep2 as P2
warnings.filterwarnings('ignore')
out = sys.argv[1]; f0 = int(sys.argv[2]); nf = int(sys.argv[3]); gpf = int(sys.argv[4]) if len(sys.argv) > 4 else 60; nocall = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
os.makedirs(out, exist_ok=True)
voc = load_vocab(); P2.voc = voc; V = voc.V; KC = CL.KC; NT = voc.NT; rnd = random.Random(7)
D = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/model/data/out/d2_train_%02d.json')

def sub(e, C, cache):
    if isinstance(e, dict):
        if 'c' in e and len(e) == 1: return expand(e['c'], C, cache)
        return e
    if not isinstance(e, list): return e
    if e and e[0] == 'call' and isinstance(e[1], dict): return ['call', int(e[1]['fn'][1:])] + [sub(x, C, cache) for x in e[2:]]
    if e and e[0] == 'lit': return e
    if e and e[0] == 'rec': return ['rec', [[f, sub(x, C, cache)] for f, x in e[1]]]
    return [sub(x, C, cache) for x in e]

def expand(cid, C, cache):
    if cid in cache: return cache[cid]
    r = sub(C[cid]['cut']['expr'], C, cache); cache[cid] = r; return r

def rows_of(c): return [([L.dec(x) for x in r['in']], L.dec(r['out'])) for r in c['table']['cases']]

held = pickle.load(open(DATA + '/held.pkl', 'rb'))['held']
hkeys = set(); hskel = set()
for r in held:
    hkeys.add(P2.tree_key(r['scope'], r['out'], r['tree']))
    if len(r['steps']) >= 8: hskel.add(P2.skel(r['tree']))
A = []; SC = []; Z = []; CI = []; CR = []; NC = []; ZC = []; seen = set(); t0 = time.time(); drops = {}
for fi in range(f0, f0 + nf):
    d = json.load(open(D % fi, encoding='utf8'))
    for g in d['graphs'][:gpf]:
        C = g['concepts']; fns = {f['id']: f for f in g['meta']['fns']}; cache = {}; zc = {}
        def zfor(k):
            if k in zc: return zc[k]
            c = C.get('f%d' % k)
            if c is None: zc[k] = None; return None
            try:
                rs = rows_of(c); n = len(rs); pick = [rs[int(i * n / min(10, n))] for i in range(min(10, n))]
                z = L.encode_spec(voc, [(a, b) for a, b in c['scope']], c['out'], [], pick)
            except Exception: zc[k] = None; return None
            ZC.append(np.clip(np.nan_to_num(z, nan=0.0, posinf=1.0, neginf=-1.0), -60000, 60000).astype(np.float16)); zc[k] = len(ZC) - 1; return zc[k]
        for cid, c in C.items():
            if c.get('size', 99) > 20: continue
            owner = int(cid.split('.')[0][1:])
            try:
                rows = rows_of(c)
                if len(rows) < 4: continue
                scope = [(a, b) for a, b in c['scope']]; sk = [L.tk(b) for _, b in scope]; ok = L.tk(c['out'])
                if len(sk) > 6 or any(k not in voc.tid for k in sk) or ok not in voc.tid: continue
                cands = []; k = owner - 1
                while k >= 0 and len(cands) < KC:
                    f = fns.get(k)
                    if f is not None:
                        pt = [L.tk(p[1]) for p in f['params']]; rt = L.tk(f['ret'])
                        if all(x in voc.tid for x in pt) and rt in voc.tid and zfor(k) is not None: cands.append(dict(id=k, ptypes=pt, ret=rt, z=zfor(k)))
                    k -= 1
                CL.set_cands(voc, cands)
                e = expand(cid, C, cache); ctx = {a: L.tk(b) for a, b in scope}
                tree = L.parse(e, ctx, [], [a for a, _ in scope])
                arr, sc = P2.steps_arr(tree, scope, c['out'])
                ncall = int((arr[:, 12] >= V).sum())
                if ncall == 0 and (not cands or rnd.random() > nocall): continue
                key = P2.tree_key(scope, c['out'], tree)
                if key in seen: drops['dup'] = drops.get('dup', 0) + 1; continue
                if key in hkeys: drops['held'] = drops.get('held', 0) + 1; continue
                if len(arr) >= 8 and P2.skel(tree) in hskel: drops['skel'] = drops.get('skel', 0) + 1; continue
                seen.add(key)
                z = L.encode_spec(voc, scope, c['out'], [], rnd.sample(rows, min(rnd.randint(4, 8), len(rows))))
                z = np.clip(np.nan_to_num(z, nan=0.0, posinf=1.0, neginf=-1.0), -60000, 60000).astype(np.float16)
            except Exception as ex:
                drops['err'] = drops.get('err', 0) + 1; continue
            ci = np.full(KC, -1, np.int32); cr = np.full(KC, NT, np.int16)
            for j, cd in enumerate(cands): ci[j] = cd['z']; cr[j] = voc.tid[cd['ret']]
            A.append(arr); SC.append(sc); Z.append(z); CI.append(ci); CR.append(cr); NC.append(ncall)
    print('file', fi, 'items', len(A), 'with call', sum(1 for x in NC if x), 'calls', sum(NC), drops, '%.0fs' % (time.time() - t0), flush=True)
off = np.concatenate([[0], np.cumsum([len(a) for a in A])]).astype(np.int64)
np.save(out + '/steps.npy', np.concatenate(A)); np.save(out + '/off.npy', off); np.save(out + '/scope.npy', np.stack(SC)); np.save(out + '/Z.npy', np.stack(Z)[:, None, :])
np.save(out + '/src.npy', np.full(len(A), 6, np.int8)); np.save(out + '/size.npy', np.array([len(a) for a in A])); np.save(out + '/ci.npy', np.stack(CI)); np.save(out + '/cret.npy', np.stack(CR))
np.save(out + '/ZC.npy', np.stack(ZC)); np.save(out + '/ncall.npy', np.array(NC, np.int16))
json.dump({'N': len(A), 'items_with_call': sum(1 for x in NC if x), 'call_steps': int(sum(NC)), 'drops': drops}, open(out + '/meta.json', 'w')); print('done', len(A))
