"""prep_fact.py: factory jsonl + old real items -> ONE training array set (data/all/) with hold-out by structure.
usage: python prep_fact.py out_dir fact1.jsonl fact2.jsonl ...
Steps: parse each program to a token tree (drops: not in vocab), key = signature + tree, dedupe, drop exact matches of held-out eval items, drop
skeleton matches (literals and variable numbers removed) of held-out items of size >= 8, make the table-only spec vector Z (4-12 visible rows).
Writes steps.npy off.npy scope.npy Z.npy (N,1,Dz) src.npy size.npy meta.json. src: 0 real, 1 gen, 2 mut, 3 graft."""
import sys, os, json, pickle, random, time, re
import numpy as np
from multiprocessing import Pool
import m16lib as L
from common import *
voc = None
SRC = {'gen': 1, 'mut': 2, 'graft': 3}

def init():
    global voc; voc = load_vocab()

def skel(t):
    tok, kids = t
    if tok.startswith('N:') or tok.startswith('S:'): tok = tok[0]
    elif tok.startswith('IN'): tok = 'IN'
    elif re.fullmatch(r'B\d', tok): tok = 'B'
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
    NT = voc.NT; rows = []
    for j, s in enumerate(steps):
        b = [voc.tid[x] for x in s['bound'][:4]] + [NT] * 4
        rows.append([s['parent'], s['gp'], s['sib'], s['slot'], voc.tid[s['T']], s['depth'], b[0], b[1], b[2], b[3], s['pend'], j, s['target']])
    sc = [voc.tid[L.tk(t)] for _, t in scope][:6]; sc += [NT] * (6 - len(sc))
    return np.array(rows, np.int16), np.array(sc, np.int16)

def work(args):
    idx, line = args
    try:
        r = json.loads(line); scope = [(a, t) for a, t in r['scope']]
        for _, t in scope: L.reg(t)
        L.reg(r['out'])
        ctx = {a: L.tk(t) for a, t in scope}
        tree = L.parse(r['expr'], ctx, [], [a for a, _ in scope])
        arr, sc = steps_arr(tree, scope, r['out'])
        rnd = random.Random(idx); n = len(r['rows']); k = rnd.randint(4, 12); sel = rnd.sample(range(n), min(k, n))
        vis = [([L.dec(x) for x in r['rows'][i]['in']], L.dec(r['rows'][i]['out'])) for i in sel]
        z = L.encode_spec(voc, scope, r['out'], [], vis); z = np.nan_to_num(z, nan=0.0, posinf=1.0, neginf=-1.0).astype(np.float16)
        return tree_key(scope, r['out'], tree), skel(tree), len(arr), arr, sc, z, SRC[r.get('src', 'gen')], None
    except Exception as e:
        return None, None, 0, None, None, None, 0, type(e).__name__

if __name__ == '__main__':
    out = sys.argv[1]; files = sys.argv[2:]; os.makedirs(out, exist_ok=True); t0 = time.time()
    voc = load_vocab(); init()
    held = pickle.load(open(DATA + '/held.pkl', 'rb'))['held']
    hkeys = set(); hskel = set()
    for r in held:
        k = tree_key(r['scope'], r['out'], r['tree']); hkeys.add(k)
        if len(r['steps']) >= 8: hskel.add(skel(r['tree']))
    print('held keys', len(hkeys), 'held skeletons (size>=8)', len(hskel), flush=True)
    meta = {'dropped': {}, 'src_in': {}, 'src_kept': {}}
    # real items (old pipeline)
    cp = DATA + '/real_compact.pkl'
    if not os.path.exists(cp):   # one-time export from the old M16b pickle (needs model/m16b/out/train_AB.pkl); ships with the repo afterwards
        d = pickle.load(open(os.environ.get('REAL_PKL', '../../model/m16b/out/train_AB.pkl'), 'rb'))
        comp = [(r['scope'], r['out'], r['tree'], len(r['steps']), np.nan_to_num(d['ZB'][i, 0].astype(np.float32), nan=0.0, posinf=1.0, neginf=-1.0).astype(np.float16)) for i, r in enumerate(d['train'])]
        pickle.dump(comp, open(cp, 'wb'), protocol=4); del d
    comp = pickle.load(open(cp, 'rb'))
    seen = set(); A = []; SC = []; Z = []; SRCs = []; KEYS = []
    def drop(why): meta['dropped'][why] = meta['dropped'].get(why, 0) + 1
    for scope, out_t, tree, n, z in comp:
        k = tree_key(scope, out_t, tree); sk = skel(tree)
        meta['src_in']['real'] = meta['src_in'].get('real', 0) + 1
        if k in seen: drop('real_dup'); continue
        if k in hkeys: drop('real_heldout_exact'); continue
        if n >= 8 and sk in hskel: drop('real_heldout_skeleton'); continue
        seen.add(k); KEYS.append((k, sk, n))
        arr, sc = steps_arr(tree, scope, out_t); A.append(arr); SC.append(sc); Z.append(z); SRCs.append(0)
    del comp
    print('real kept', len(A), meta['dropped'], '%.0fs' % (time.time() - t0), flush=True)
    # factory
    def lines():
        i = 0
        for fn in files:
            for line in open(fn, encoding='utf8'):
                if line.strip(): yield (i, line); i += 1
    with Pool(2, initializer=init) as P:
        for n, (k, sk, n_steps, arr, sc, z, src, err) in enumerate(P.imap(work, lines(), chunksize=500)):
            meta['src_in'][str(src)] = meta['src_in'].get(str(src), 0) + 1
            if err: drop('fact_' + err); continue
            if k in seen: drop('fact_dup'); continue
            if k in hkeys: drop('fact_heldout_exact'); continue
            if n_steps >= 8 and sk in hskel: drop('fact_heldout_skeleton'); continue
            seen.add(k); KEYS.append((k, sk, n_steps)); A.append(arr); SC.append(sc); Z.append(z); SRCs.append(src)
            if n % 50000 == 0: print(n, len(A), '%.0fs' % (time.time() - t0), flush=True)
    pickle.dump({'keys': KEYS, 'hkeys': hkeys, 'hskel': hskel}, open(out + '/keys.pkl', 'wb'))
    off = np.concatenate([[0], np.cumsum([len(a) for a in A])]).astype(np.int64)
    np.save(out + '/steps.npy', np.concatenate(A)); np.save(out + '/off.npy', off); np.save(out + '/scope.npy', np.stack(SC))
    np.save(out + '/Z.npy', np.stack(Z)[:, None, :]); np.save(out + '/src.npy', np.array(SRCs, np.int8)); sizes = np.array([len(a) for a in A]); np.save(out + '/size.npy', sizes)
    for s in range(4): meta['src_kept'][str(s)] = int((np.array(SRCs) == s).sum())
    meta['N'] = len(A); meta['size_mix'] = {'<=4': float((sizes <= 4).mean()), '5-7': float(((sizes > 4) & (sizes <= 7)).mean()), '8-12': float(((sizes > 7) & (sizes <= 12)).mean()), '13-20': float(((sizes > 12) & (sizes <= 20)).mean()), '>20': float((sizes > 20).mean())}
    meta['secs'] = time.time() - t0; json.dump(meta, open(out + '/meta.json', 'w'), indent=1); print(json.dumps(meta))
