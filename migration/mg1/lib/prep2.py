"""prep2.py (G2): factory2 jsonl (+ callee library) -> training arrays in out_dir (same layout as gpu/lib/prep_fact.py plus ci.npy, cret.npy, ZC.npy for CALL tokens).
usage: python prep2.py out_dir callees.json fact1.jsonl fact2.jsonl ...
- dedupe by (signature, tree); drop exact matches of held-out eval items; drop skeleton matches of held-out items of size >= 8.
- visible rows: 5-8 of the 30 stored loop-style rows (the loop shows 6).
- items with `callees` get CALL tokens: slot k = k-th callee of the item (parse hook from calllib), callee spec vectors in ZC (one per library callee)."""
import sys, os, json, pickle, random, time, re
import numpy as np
from multiprocessing import Pool
import m16lib as L
import calllib as CL
from common import *
voc = None; LIBZ = None; LIB = None
KC = CL.KC

def init():
    global voc; voc = load_vocab()

def init2(callf):
    global voc, LIB; voc = load_vocab(); LIB = json.load(open(callf, encoding='utf8'))

def skel(t):
    tok, kids = t
    if tok.startswith('N:') or tok.startswith('S:'): tok = tok[0]
    elif tok.startswith('IN'): tok = 'IN'
    elif re.fullmatch(r'B\d', tok): tok = 'B'
    elif tok.startswith('CALL'): tok = 'CALL'
    return tok if not kids else tok + '(' + ','.join(skel(k) for k in kids) + ')'

def tree_key(scope, out, tree):
    return '|'.join(L.tk(t) for _, t in scope) + '>' + L.tk(out) + ':' + L.show(tree)

def steps_arr(tree, scope, out):
    steps = L.flatten_tree(tree, voc, L.tk(out), [L.tk(t) for _, t in scope]); order = []
    def walk(n):
        order.append(len(n[1]))
        for c in n[1]: walk(c)
    walk(tree); stack = 1
    for st, nk in zip(steps, order):
        stack -= 1; st['pend'] = stack; stack += nk
    NT = voc.NT; V = voc.V; rows = []
    for j, s in enumerate(steps):
        b = [voc.tid[x] for x in s['bound'][:4]] + [NT] * 4
        rows.append([min(s['parent'], V), min(s['gp'], V), min(s['sib'], V), s['slot'], voc.tid[s['T']], s['depth'], b[0], b[1], b[2], b[3], s['pend'], j, s['target']])
    sc = [voc.tid[L.tk(t)] for _, t in scope][:6]; sc += [NT] * (6 - len(sc))
    return np.array(rows, np.int16), np.array(sc, np.int16)

def lib_z(c):
    rs = c['rows']; n = len(rs); pick = [rs[int(i * n / min(10, n))] for i in range(min(10, n))]
    vis = [([L.dec(x) for x in r['in']], L.dec(r['out'])) for r in pick]
    for _, t in c['params']: L.reg(t)
    L.reg(c['ret'])
    return np.nan_to_num(L.encode_spec(voc, [(a, b) for a, b in c['params']], c['ret'], [], vis), nan=0.0, posinf=1.0, neginf=-1.0).astype(np.float16)

def work(args):
    idx, line = args
    try:
        r = json.loads(line); scope = [(a, t) for a, t in r['scope']]
        for _, t in scope: L.reg(t)
        L.reg(r['out'])
        ctx = {a: L.tk(t) for a, t in scope}
        cal = []
        for lid in r.get('callees', []):
            c = LIB[lid]; pt = [L.tk(x[1]) for x in c['params']]; rt = L.tk(c['ret'])
            if all(x in voc.tid for x in pt) and rt in voc.tid: cal.append(dict(id=lid, ptypes=pt, ret=rt))
        if r.get('callees') is not None: CL.set_cands(voc, cal)
        tree = L.parse(r['expr'], ctx, [], [a for a, _ in scope])
        arr, sc = steps_arr(tree, scope, r['out'])
        rnd = random.Random(idx); n = len(r['rows']); k = rnd.randint(5, 8); sel = rnd.sample(range(n), min(k, n))
        vis = [([L.dec(x) for x in r['rows'][i]['in']], L.dec(r['rows'][i]['out'])) for i in sel]
        z = L.encode_spec(voc, scope, r['out'], [], vis); z = np.clip(np.nan_to_num(z, nan=0.0, posinf=1.0, neginf=-1.0), -60000, 60000).astype(np.float16)
        ci = np.full(KC, -1, np.int32); cr = np.full(KC, voc.NT, np.int16)
        for j, c in enumerate(cal[:KC]): ci[j] = c['id']; cr[j] = voc.tid[c['ret']]
        ncall = int((arr[:, 12] >= voc.V).sum())
        if r.get('callees') and ncall == 0: pass
        return tree_key(scope, r['out'], tree), skel(tree), len(arr), arr, sc, z, {'gen': 1, 'mut': 2, 'graft': 3, 'real': 4, 'call': 5}[r.get('src', 'gen')], ci, cr, ncall, None
    except Exception as e:
        return None, None, 0, None, None, None, 0, None, None, 0, type(e).__name__

if __name__ == '__main__':
    out = sys.argv[1]; callf = sys.argv[2]; files = sys.argv[3:]; os.makedirs(out, exist_ok=True); t0 = time.time()
    voc = load_vocab(); init()
    LIB = json.load(open(callf, encoding='utf8'))
    ZCl = []
    for c in LIB: ZCl.append(lib_z(c))
    ZC = np.stack(ZCl)
    held = pickle.load(open(DATA + '/held.pkl', 'rb'))['held']
    hkeys = set(); hskel = set()
    for r in held:
        k = tree_key(r['scope'], r['out'], r['tree']); hkeys.add(k)
        if len(r['steps']) >= 8: hskel.add(skel(r['tree']))
    print('held keys', len(hkeys), 'skeletons', len(hskel), flush=True)
    meta = {'dropped': {}, 'src_kept': {}}
    seen = set(); A = []; SC = []; Z = []; SRCs = []; CI = []; CR = []; NC = []
    def drop(why): meta['dropped'][why] = meta['dropped'].get(why, 0) + 1
    def lines():
        i = 0
        for fn in files:
            for line in open(fn, encoding='utf8'):
                if line.strip(): yield (i, line); i += 1
    with Pool(int(os.environ.get('NPROC', 1)), initializer=init2, initargs=(callf,)) as P:
        for n, (k, sk, n_steps, arr, sc, z, src, ci, cr, ncall, err) in enumerate(P.imap(work, lines(), chunksize=200)):
            if err: drop('err_' + err); continue
            if k in seen: drop('dup'); continue
            if k in hkeys: drop('heldout_exact'); continue
            if n_steps >= 8 and sk in hskel: drop('heldout_skeleton'); continue
            seen.add(k); A.append(arr); SC.append(sc); Z.append(z); SRCs.append(src); CI.append(ci); CR.append(cr); NC.append(ncall)
            if n % 20000 == 0: print(n, len(A), '%.0fs' % (time.time() - t0), flush=True)
    off = np.concatenate([[0], np.cumsum([len(a) for a in A])]).astype(np.int64)
    np.save(out + '/steps.npy', np.concatenate(A)); np.save(out + '/off.npy', off); np.save(out + '/scope.npy', np.stack(SC))
    np.save(out + '/Z.npy', np.stack(Z)[:, None, :]); np.save(out + '/src.npy', np.array(SRCs, np.int8)); sizes = np.array([len(a) for a in A]); np.save(out + '/size.npy', sizes)
    np.save(out + '/ci.npy', np.stack(CI)); np.save(out + '/cret.npy', np.stack(CR)); np.save(out + '/ZC.npy', ZC); np.save(out + '/ncall.npy', np.array(NC, np.int16))
    for s in range(1, 6): meta['src_kept'][str(s)] = int((np.array(SRCs) == s).sum())
    meta['N'] = len(A); meta['items_with_call'] = int((np.array(NC) > 0).sum()); meta['call_steps'] = int(sum(NC))
    meta['size_mix'] = {'<=4': float((sizes <= 4).mean()), '5-7': float(((sizes > 4) & (sizes <= 7)).mean()), '8-12': float(((sizes > 7) & (sizes <= 12)).mean()), '13-20': float(((sizes > 12) & (sizes <= 20)).mean()), '>20': float((sizes > 20).mean())}
    meta['secs'] = time.time() - t0; json.dump(meta, open(out + '/meta.json', 'w'), indent=1); print(json.dumps(meta))
