"""dec.py: the M16 tree decoder as a LEAF realiser inside the M14 loop. Uses srv commands tab / dcheck / daccept."""
import json, random, time, warnings, os, math, numpy as np
import calllib as CL
import os
import m16lib as L
if os.environ.get('F1_ZMASK'):
    _orig_enc = L.encode_spec
    def _enc(*a, **k):
        z = _orig_enc(*a, **k).copy(); z[1431:] = 0; return z
    L.encode_spec = _enc
from common import load_vocab
from net import Dims, Net, node_features
from gen import Sampler
from net import node_features
warnings.filterwarnings('ignore')


CAP = 22
class TAdapter:
    """numpy-facing wrapper of a torch TNet (tnet2): .dm, .p['Wz'], forward_from(X,P,idx,mask) -> (logits, cache) with cache[6] = last hidden (for the call head)"""
    def __init__(self, net):
        import torch
        self.net = net.eval(); self.dm = net.dm; self.p = {'Wz': net.Wz.weight.detach().numpy().T.copy()}; self.torch = torch
    def forward_from(self, X, P, idx, mask, train=False, rng=None):
        torch = self.torch
        with torch.no_grad():
            Xt = torch.from_numpy(X); Pt = torch.from_numpy(np.ascontiguousarray(P[idx])); mt = torch.from_numpy(mask)
            lg, a = self.net.trunk(Xt, Pt, True); lg = lg.masked_fill(~mt, -1e9)
        return lg.numpy(), [None] * 6 + [a.numpy()]

class CSampler(Sampler):
    def sample(self, scope, outT, z, K, temp, rng, cal=None):
        voc = self.voc; dm = self.dm; V = voc.V; NT = voc.NT; net = self.net; hd = self.head; KC = CL.KC
        cands = cal['cands'] if cal else []; nc = len(cands)
        P = (z.astype(np.float32) @ net.p['Wz'])[None, :]
        sk = [L.tk(t) for _, t in scope]; oT = L.tk(outT)
        S = []
        for k in range(K):
            root = [None, []]
            S.append(dict(stack=[dict(T=oT, par=voc.NONE, gp=voc.NONE, sib=voc.NONE, slot=0, dep=0, bound=[], node=root, pnode=None, idx=0)],
                          bag=np.zeros(V, np.float32), n=0, root=root, lp=0.0, dead=False, greedy=(k == 0)))
        cl = lambda x: min(x, V)
        while True:
            act = [s for s in S if s['stack'] and not s['dead']]
            if not act: break
            holes = []; masks = []; cmask = []
            for s in act:
                h = s['stack'].pop(); holes.append(h)
                m = voc.mask(h['T'], sk, h['bound'])
                cm = np.zeros(KC, bool)
                for j, c in enumerate(cands): cm[j] = (c['ret'] == h['T'])
                if s['n'] + len(s['stack']) + 1 >= CAP:
                    lm = voc.leafmask(h['T'], sk, h['bound'])
                    if lm.any(): m = lm; cm[:] = False
                masks.append(m); cmask.append(cm)
            M = len(act)
            bt = lambda h, i: voc.tid[h['bound'][i]] if len(h['bound']) > i else NT
            ar = lambda L: np.array(L, np.int64)
            sib = []
            for h in holes:
                if h['pnode'] is not None and h['idx'] > 0: sib.append(cl(voc.id[h['pnode'][1][h['idx'] - 1][0]]))
                else: sib.append(voc.NONE)
            X = node_features(dm, ar([h['par'] for h in holes]), ar([h['gp'] for h in holes]), np.array(sib), ar([h['slot'] for h in holes]),
                              ar([voc.tid[h['T']] for h in holes]), ar([h['dep'] for h in holes]), ar([bt(h, 0) for h in holes]), ar([bt(h, 1) for h in holes]),
                              ar([bt(h, 2) for h in holes]), ar([len(s['stack']) for s in act]), ar([s['n'] for s in act]), np.stack([s['bag'] for s in act]))
            lg, cache = net.forward_from(X, P, np.zeros(M, np.int64), np.stack(masks))
            if nc:
                a2 = cache[6]; KZ = np.zeros((M, KC, CL.DH), np.float32); KZ[:, :nc] = cal['KZ'][None]
                sc = hd.scores(a2, KZ); sc = np.where(np.stack(cmask), sc, -1e4)
            else: sc = np.full((M, KC), -1e4, np.float32)
            full = np.concatenate([lg, sc], 1)
            full = full - full.max(1, keepdims=True); pr = np.exp(full); pr /= pr.sum(1, keepdims=True)
            gr = np.array([s['greedy'] for s in act])
            if temp <= 0: T_all = pr.argmax(1)
            else:
                q = pr ** (1.0 / temp); q /= q.sum(1, keepdims=True)
                cs = np.cumsum(q, 1); u = rng.random_sample(M)[:, None] * cs[:, -1:]
                T_all = np.minimum((cs < u).sum(1), V + KC - 1)
                T_all = np.where(gr, pr.argmax(1), T_all)
            LP = np.log(pr[np.arange(M), T_all] + 1e-12)
            for i, (s, h) in enumerate(zip(act, holes)):
                t = int(T_all[i])
                s['lp'] += float(LP[i])
                if t >= V: tok = 'CALL%d' % (t - V); tid = voc.NONE
                else: tok = voc.toks[t]; tid = t; s['bag'][t] += 1
                h['node'][0] = tok; s['n'] += 1
                if s['n'] > 40: s['dead'] = True; continue
                ds = voc.kids(tok, h['T']); kids = [[None, []] for _ in ds]; h['node'][1] = kids
                for j in range(len(ds) - 1, -1, -1):
                    cT, push = ds[j]
                    nb = h['bound'] if push is None else (list(reversed(push)) + h['bound'])
                    s['stack'].append(dict(T=cT, par=tid, gp=h['par'], sib=0, slot=min(j, 7), dep=min(h['dep'] + 1, 15), bound=nb, node=kids[j], pnode=h['node'], idx=j))
        out = {}
        for s in S:
            if s['dead'] or s['stack']: continue
            def tup(n): return (n[0], [tup(c) for c in n[1]])
            tr = tup(s['root']); key = L.show(tr)
            if key not in out: out[key] = (tr, s['lp'])
        return list(out.values())

class Realiser:
    def __init__(self, netp, K=96, R=4, temp=1.0, seed=3, max_calls=10 ** 9):
        self.voc = load_vocab(); self.head = None
        if netp.endswith('.pt'):
            import torch, tnet2 as T; torch.set_num_threads(1)
            tn = T.load(netp, self.voc); net = TAdapter(tn); self.dm = net.dm; self.S = Sampler(self.voc, net)
            if tn.hascall and os.environ.get('CALLHEAD', 'torch') == 'torch':
                H, Dz = tn.H, tn.dm.Dz; self.head = CL.Head(H, Dz)
                self.head.p = dict(Wq=tn.Wq.weight.detach().numpy().T.copy(), Wk=tn.Wk.weight.detach().numpy().T.copy(), wb=tn.wb.weight.detach().numpy()[0].copy(), bk=tn.bk.detach().numpy().copy(), b0=tn.b0.detach().numpy().copy())
                self.S = CSampler(self.voc, net); self.S.head = self.head
        else:
            meta = json.load(open(netp + '.json'))
            self.dm = Dims(self.voc, meta['Dz']); net = Net(self.dm, meta['H']); net.load(netp); self.S = Sampler(self.voc, net)
            if os.environ.get('CALLHEAD'):
                self.head = CL.Head(meta['H'], meta['Dz']); self.head.load(os.environ['CALLHEAD']); self.S = CSampler(self.voc, net); self.S.head = self.head
        self.K = K; self.R = R; self.temp = temp; self.rng = random.Random(seed); self.nrng = np.random.RandomState(seed)
        self.st = dict(calls=0, skipped=0, ok=0, secs=0.0, binder_ok=0, tried_ids=[], ok_ids=[]); self.max_calls = max_calls
        self.tried = set(); self.memo = {}; self.pkey = ''
    def realise(self, srv, cid, hard=False):
        if cid in self.tried and not hard: return None
        self.tried.add(cid)
        import zlib; sd = zlib.crc32((cid+('|hard' if hard else '')).encode()); self.rng = random.Random(sd); self.nrng = np.random.RandomState(sd % (2**31))
        if (not hard) and self.st['calls'] - self.st.get('calls_proj_start', 0) >= self.max_calls: return None
        HK = int(os.environ.get('HK', 300)); HR = int(os.environ.get('HR', 6)); HT = [float(x) for x in os.environ.get('HT', '0.8,1.2,1.6').split(',')]
        voc = self.voc; t0 = time.time()
        tab = srv.call('tab', cid=cid, n=200)
        names = tab['names']; types = tab['types']; outT = tab['ty']
        mk = None
        if os.environ.get('DECMEMO'):
            import zlib as _z
            mk = (self.pkey, cid, hard, _z.crc32(json.dumps([names, types, outT, tab['cases']]).encode()))
            if mk in self.memo:
                me = self.memo[mk]; self.st['memo_hit'] = self.st.get('memo_hit', 0) + 1
                if me is None: self.st['memo_fail'] = self.st.get('memo_fail', 0) + 1; return None
                rr_ = srv.call('dcheck', cid=cid, cands=[me], vis=[])['res']
                if rr_[0]['a']:
                    srv.call('daccept', cid=cid, expr=me); self.st['ok'] += 1; self.st['memo_ok'] = self.st.get('memo_ok', 0) + 1
                    return dict(ok=True, kids=[], uses=[], head='dec', expr=json.dumps(me)[:200])
        try:
            sk = [L.tk(t) for t in types]; ok = L.tk(outT)
            if len(types) > 6 or any(k not in voc.tid for k in sk) or ok not in voc.tid or not tab['cases']: self.st['skipped'] += 1; return None
        except Exception: self.st['skipped'] += 1; return None
        self.st['calls'] += 1
        scope = [(n, t) for n, t in zip(names, types)]; sc = [(n, L.tk(t)) for n, t in scope]
        rows = [([L.dec(x) for x in c['in']], L.dec(c['out'])) for c in tab['cases']]; n = len(rows)
        vis = sorted(self.rng.sample(range(n), min(6, n)))
        res_ok = None; cal = None
        if self.head is not None:
            try:
                cs = srv.call('callees', cid=cid, k=CL.KC)['callees']; cands = []; Zs = []
                for c in cs:
                    pt = [L.tk(x) for x in c['ptypes']]; rt = L.tk(c['ret'])
                    if len(pt) > 6 or any(x not in voc.tid for x in pt) or rt not in voc.tid: continue
                    rws = [([L.dec(x) for x in r['in']], L.dec(r['out'])) for r in c['rows']]
                    zc = L.encode_spec(voc, list(zip(c['pnames'], c['ptypes'])), c['ret'], [], rws)
                    cands.append(dict(id=c['id'], ptypes=pt, ret=rt)); Zs.append(zc)
                if cands:
                    CL.set_cands(voc, cands); cal = dict(cands=cands, KZ=(np.stack(Zs) @ self.head.p['Wk']).astype(np.float32))
                    self.st['call_ctx'] = self.st.get('call_ctx', 0) + 1
            except Exception as ex: cal = None
        seen_ = set()
        for rd in range(HR if hard else self.R):
            K_ = HK if hard else self.K; T_ = HT[rd % len(HT)] if hard else self.temp
            z = L.encode_spec(voc, scope, outT, [], [rows[i] for i in vis])
            cands = self.S.sample(scope, outT, z, K_, T_, self.nrng, cal) if self.head is not None else self.S.sample(scope, outT, z, K_, T_, self.nrng); cands.sort(key=lambda c: -c[1])
            exprs = []
            for tr, lp in cands:
                try: exprs.append(L.build(tr, ok, voc, sc, []))
                except Exception: pass
            if os.environ.get('DECDEDUP'):
                keep = []
                for e in exprs:
                    k_ = json.dumps(e, sort_keys=True)
                    if k_ in seen_: self.st['dedup'] = self.st.get('dedup', 0) + 1; continue
                    seen_.add(k_); keep.append(e)
                exprs = keep
            if not exprs: continue
            r = srv.call('dcheck', cid=cid, cands=exprs, vis=vis)['res']
            acc = [i for i, x in enumerate(r) if x['v'] and x['a']]
            if acc:
                e = exprs[acc[0]]; srv.call('daccept', cid=cid, expr=e); res_ok = e
                kk = 'rd_hard' if hard else 'rd_norm'; self.st[kk] = self.st.get(kk, '') + str(rd) + ','; break
            cnt = {}
            for i, x in enumerate(r):
                if x['v']:
                    for b in x['bad']: cnt[b] = cnt.get(b, 0) + 1
            for b in sorted(cnt, key=lambda b: -cnt[b])[:4]:
                if b not in vis: vis.append(b)
            vis.sort()
        self.st['secs'] += time.time() - t0
        if mk is not None: self.memo[mk] = res_ok
        if res_ok is not None:
            self.st['ok'] += 1; s = json.dumps(res_ok)
            if '"map"' in s or '"fold"' in s or '"filter"' in s: self.st['binder_ok'] += 1
            try: open(os.environ.get('DECLOG','out/dec_exprs.log'), 'a', encoding='utf8').write(json.dumps(dict(cid=cid, rows=n, expr=res_ok)) + chr(10))
            except Exception: pass
            return dict(ok=True, kids=[], uses=[], head='dec', expr=s[:200])
        return None
