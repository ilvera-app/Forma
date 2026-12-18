"""gen.py: sampling from the tree decoder + CEGIS loop with the checker.
usage: python gen.py <net.npz> <mode: spec|noz|control> <out.jsonl> [K] [R] [temp] [shard i/n] [limit]"""
import re, sys, json, pickle, random, subprocess, time, warnings, os
import numpy as np
import m16lib as L
from common import *
from net import *
warnings.filterwarnings('ignore')
CAP = 22

class Sampler:
    def __init__(self, voc, net):
        self.voc = voc; self.net = net; self.dm = net.dm

    def sample(self, scope, outT, z, K, temp, rng):
        voc = self.voc; dm = self.dm; V = voc.V; NT = voc.NT; net = self.net
        P = (z.astype(np.float32) @ net.p['Wz'])[None, :]
        sk = [L.tk(t) for _, t in scope]; oT = L.tk(outT); voc.cursig = (tuple(sk), oT)
        S = []
        for k in range(K):
            root = [None, []]
            S.append(dict(stack=[dict(T=oT, par=voc.NONE, gp=voc.NONE, sib=voc.NONE, slot=0, dep=0, bound=[], node=root, pnode=None, idx=0)],
                          bag=np.zeros(V, np.float32), n=0, root=root, lp=0.0, dead=False, greedy=(k == 0)))
        while True:
            act = [s for s in S if s['stack'] and not s['dead']]
            if not act: break
            holes = []; masks = []
            for s in act:
                h = s['stack'].pop(); holes.append(h)
                m = voc.mask(h['T'], sk, h['bound'])
                if s['n'] + len(s['stack']) + 1 >= CAP:
                    lm = voc.leafmask(h['T'], sk, h['bound'])
                    if lm.any(): m = lm
                masks.append(m)
            M = len(act)
            g = lambda f: np.array([f(s, h) for s, h in zip(act, holes)], np.int64)
            sib = []
            for h in holes:
                if h['pnode'] is not None and h['idx'] > 0: sib.append(voc.id[h['pnode'][1][h['idx'] - 1][0]])
                else: sib.append(voc.NONE)
            bt = lambda h, i: voc.tid[h['bound'][i]] if len(h['bound']) > i else NT
            X = node_features(dm, g(lambda s, h: h['par']), g(lambda s, h: h['gp']), np.array(sib), g(lambda s, h: h['slot']), g(lambda s, h: voc.tid[h['T']]),
                              g(lambda s, h: h['dep']), g(lambda s, h: bt(h, 0)), g(lambda s, h: bt(h, 1)), g(lambda s, h: bt(h, 2)),
                              g(lambda s, h: len(s['stack'])), g(lambda s, h: s['n']), np.stack([s['bag'] for s in act]))
            lg, _ = net.forward_from(X, P, np.zeros(M, np.int64), np.stack(masks))
            lg = lg - lg.max(1, keepdims=True); pr = np.exp(lg); pr /= pr.sum(1, keepdims=True)
            for i, (s, h) in enumerate(zip(act, holes)):
                p = pr[i]
                if s['greedy'] or temp <= 0: t = int(p.argmax())
                else:
                    q = p ** (1.0 / temp); q /= q.sum(); t = int(rng.choice(V, p=q))
                s['lp'] += float(np.log(p[t] + 1e-12)); tok = voc.toks[t]
                h['node'][0] = tok; s['bag'][t] += 1; s['n'] += 1
                if s['n'] > 40: s['dead'] = True; continue
                ds = voc.kids(tok, h['T']); kids = [[None, []] for _ in ds]; h['node'][1] = kids
                for j in range(len(ds) - 1, -1, -1):
                    cT, push = ds[j]
                    nb = h['bound'] if push is None else (list(reversed(push)) + h['bound'])
                    s['stack'].append(dict(T=cT, par=t, gp=h['par'], sib=0, slot=min(j, 7), dep=min(h['dep'] + 1, 15), bound=nb, node=kids[j], pnode=h['node'], idx=j))
        out = {}
        for s in S:
            if s['dead'] or s['stack']: continue
            def tup(n): return (n[0], [tup(c) for c in n[1]])
            tr = tup(s['root']); key = L.show(tr)
            if key not in out: out[key] = (tr, s['lp'])
        return list(out.values())

class Checker:
    def __init__(self):
        env = dict(os.environ); env['NODE_PATH'] = os.environ.get('NODE_MODULES', (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/tsmeasure/tools/node_modules'))
        self.p = subprocess.Popen(['node', HERE + '/checker.ts'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding='utf8', env=env, cwd=HERE)
    def ask(self, q):
        self.p.stdin.write(json.dumps(q) + '\n'); self.p.stdin.flush()
        return json.loads(self.p.stdout.readline())['res']
    def close(self): self.p.kill()

def run_item(it, voc, S, chk, mode, K, R, temp, rng, nvis0=6, ck=0):
    scope = [(a, t) for a, t in it['scope']]; rows = it['rows']; n = len(rows)
    stm = it['stm'] if mode in ('spec', 'noz') else [x for x in it['stm'] if not re.match(r'^result = ', x)] if mode in ('A', 'controlA') else []   # A/controlA: formula statements removed; B/controlB: no statements
    wire = [dict(r) for r in rows]
    if mode in ('control', 'controlA', 'controlB'):
        outs = [r['out'] for r in rows]; wire = [{'in': r['in'], 'out': outs[(i + 7) % n]} for i, r in enumerate(rows)]
    dec_rows = [([L.dec(x) for x in r['in']], L.dec(r['out'])) for r in wire]
    vis = sorted(rng.sample(range(n), min(nvis0, n))); checks = 0; sizes = []
    sc = [(a, L.tk(t)) for a, t in scope]
    for rd in range(R):
        z = np.zeros(S.dm.Dz, np.float32) if mode == 'noz' else L.encode_spec(voc, scope, it['out'], stm, [dec_rows[i] for i in vis])
        cands = S.sample(scope, it['out'], z, K, temp, rng)
        cands.sort(key=lambda c: -c[1])
        exprs = []; trees = []
        for tr, lp in cands:
            try: exprs.append(L.build(tr, L.tk(it['out']), voc, sc, [])); trees.append(tr)
            except Exception: pass
        if not exprs: continue
        res = chk.ask({'id': ck, 'fid': it['g'] + it['c'], 'scope': scope, 'rows': wire, 'vis': vis, 'cands': exprs, 'truth': None if mode.startswith('control') else it['expr'], 'fresh': 150})
        checks += len(exprs)
        fitv = [i for i, r in enumerate(res) if r['v']]; checks += len(fitv)
        acc = [i for i in fitv if res[i]['a']]
        if acc:
            i = acc[0]; return dict(ok=True, over=bool(res[i]['o']), rounds=rd + 1, checks=checks, fsize=L.tsize(trees[i]), tree=L.show(trees[i]), nfit=len(acc))
        cnt = {}
        for i in fitv:
            for b in res[i]['bad']: cnt[b] = cnt.get(b, 0) + 1
        add = sorted(cnt, key=lambda b: -cnt[b])[:4]
        for b in add:
            if b not in vis: vis.append(b)
        vis.sort()
    return dict(ok=False, over=False, rounds=R, checks=checks)

class _Both:
    def __init__(self, r, n): self.r = r; self.n = n
    def sample(self, a, k): return self.r.sample(a, k)
    def choice(self, *a, **k): return self.n.choice(*a, **k)

def eval_set(held, seed=5, per=(300, 300, 400, 400)):
    """stratified: size buckets <=4, 5-7, 8-12, 13-20; fixed order"""
    rnd = random.Random(seed); bk = {0: [], 1: [], 2: [], 3: []}
    for r in held:
        s = r['size']
        b = 0 if s <= 4 else 1 if s <= 7 else 2 if s <= 12 else 3 if s <= 20 else None
        if b is not None and len(r['rows']) >= 12: bk[b].append(r)
    out = []
    for b in range(4):
        rnd.shuffle(bk[b]); out += bk[b][:per[b]]
    return out

if __name__ == '__main__':
    netp, mode, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    K = int(sys.argv[4]) if len(sys.argv) > 4 else 96; R = int(sys.argv[5]) if len(sys.argv) > 5 else 4
    temp = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
    sh, nsh = (int(x) for x in sys.argv[7].split('/')) if len(sys.argv) > 7 else (0, 1)
    limit = int(sys.argv[8]) if len(sys.argv) > 8 else 10 ** 9
    voc = load_vocab(); meta = json.load(open(netp + '.json')); held = pickle.load(open(DATA + '/held.pkl', 'rb'))['held']
    dm = Dims(voc, meta['Dz']); net = Net(dm, meta['H']); net.load(netp); S = Sampler(voc, net)
    allit = eval_set(held); order = list(range(len(allit))); random.Random(77).shuffle(order); order = order[:limit]
    items = [(i, allit[i]) for p, i in enumerate(order) if p % nsh == sh]
    chk = Checker(); rng = random.Random(11 + sh); np_rng = np.random.RandomState(11 + sh)
    f = open(outp, 'w', encoding='utf8'); t0 = time.time()
    for _n, (i, it) in enumerate(items):
        random.seed(i); r = random.Random(1000 + i)
        # python rng for visible rows; numpy rng for sampling
        res = run_item(it, voc, S, chk, mode, K, R, temp, _Both(r, np_rng), ck=i)
        res.update(g=it['g'], c=it['c'], size=it['size'], twin=it['twin'], lib=it['lib'], loop=any(t in it['key'] for t in ['"map"', '"fold"', '"filter"']))
        f.write(json.dumps(res) + '\n'); f.flush()
        if _n % 50 == 0: print(_n, len(items), '%.0fs' % (time.time() - t0), flush=True)
    chk.close()
