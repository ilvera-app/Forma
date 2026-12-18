"""diff14.py (M14): DIFFUSION over a whole project with the REAL checker (ts/srv.ts).
The loop knows ONLY: the signatures of the functions, tables the checker made by asking the old functions (READ), and what it kept itself.
Per round (parallel over all open concepts): one forward of the model over the whole current graph; every open concept gets its top-m (nk, op) proposals;
 - nk>0: the checker makes CHILD TABLES with the generative child head and keeps the cut only if they COMPOSE exactly to the parent's table on all rows;
 - nk=0: the checker looks for a realisation (small enumerator) that equals the table on all rows;
 - SHARPEN statements: kept only if they hold on the concept's table rows.
Children appear blurry (statements the head predicts AND the table verifies). Sharpness grows with age (round 1 blurry, 2 medium, 3 sharp = table tokens)."""
import sys, os, json, time, pickle, collections, numpy as np
import feats10 as F, net10 as N, model10 as M
from eval10 import fwd, sig_

MTRY = 2; MAXTRY = 3
VCACHE = {}; PKEY = ['']

class LNode:
    __slots__ = ('cid', 'par', 'kids', 'level', 'base', 'tab', 'known', 'op', 'nk', 'state', 'uses', 'tries', 'age', 'outk', 'leaf_dead', 'rejsig', 'tabreq')

def type_tokens(level, out, scope):
    base = ['lv:%d' % min(level, 6), 'out:' + F.tkey(out), 'oh:' + F.thead(out), 'ar:%d' % len(scope)]
    if not isinstance(out, str) and 'list' in out: base.append('oel:' + F.tkey(out['list']))
    for k, (nm, t) in enumerate(scope): base.append('in%d:%s' % (k, F.tkey(t))); base.append('ih:' + F.thead(t))
    return [F.hs(t) for t in base]

class Project:
    def __init__(self, srv, V, sigtok, sigok, parts, seed=0):
        self.srv = srv; self.V = V; self.sigtok = sigtok; self.sigok = sigok; self.rs = np.random.RandomState(seed)
        r = srv.call('open', parts=parts); self.fns = r['fns']
        self.nodes = []; self.idx = {}; self.roots = []
        self.scope = {}
        self.checks = 0; self.check_ms = 0.0; self.verify_calls = 0
        for f in self.fns:
            rr = srv.call('root', fn=f['id'])
            self.scope[f['id']] = f['params']
            self.new_node('F%d' % f['id'], -1, 0, f['ret'], f['id'])
        self.roots = list(range(len(self.nodes)))
        # start statements: tested on the root tables (the loop's own tests), up to 2 per concept
        cand = [s for s in V.sigs[:80] if s in sigok]
        for i in self.roots:
            ok = self.verify(i, cand[:60])
            self.rs.shuffle(ok); self.nodes[i].known = set(ok[:2])

    def new_node(self, cid, par, level, out, fn):
        n = LNode(); n.cid = cid; n.par = par; n.kids = []; n.level = level; n.state = 'open'; n.known = set(); n.op = None; n.nk = 0
        n.uses = []; n.tries = 0; n.age = 0; n.tab = None; n.outk = F.tkey(out); n.leaf_dead = False; n.rejsig = set(); n.tabreq = False
        n.base = type_tokens(level, out, self.scope[fn])
        i = len(self.nodes); self.nodes.append(n); self.idx[cid] = i
        if par >= 0: self.nodes[par].kids.append(i)
        return i

    def verify(self, i, sigs):
        sigs = [s for s in sigs if s in self.sigok]
        if not sigs: return []
        t0 = time.time()
        if os.environ.get('VMEMO'):
            import zlib, json as _j
            cid = self.nodes[i].cid; tb = self.srv.call('tab', cid=cid, n=200)
            key = (PKEY[0], cid, tuple(sigs), zlib.crc32(_j.dumps(tb['cases']).encode()))
            if key in VCACHE: self.check_ms += time.time() - t0; return list(VCACHE[key])
            r = self.srv.call('verify', cid=cid, sigs=sigs); VCACHE[key] = list(r['sigs'])
        else: r = self.srv.call('verify', cid=self.nodes[i].cid, sigs=sigs)
        self.check_ms += time.time() - t0
        return r['sigs']

    def tabtoks(self, i):
        n = self.nodes[i]
        if n.tab is None:
            r = self.srv.call('tab', cid=n.cid, n=200)
            fn = int(n.cid[1:].split('.')[0]); nin = len(self.scope[fn])
            n.tab = [F.hs(t) for t in F.table_tokens(r['cases'], nin)]
        return n.tab

    def view(self, present, frontier, lev):
        nodes = self.nodes
        present = sorted(present); pos = {i: k for k, i in enumerate(present)}; N_ = len(present)
        v = F.View(); v.idx = present; v.pos = pos; v.N = N_
        v.frontier = np.array([i in frontier for i in present])
        toks = np.full((N_, F.T_MAX), -1, np.int32)
        for k, i in enumerate(present):
            n = nodes[i]; tl = list(n.base); L = lev[i]
            tl.append(F.hs('sh:%d' % L))
            if L == 2: tl += self.tabtoks(i)
            tl.append(F.hs('ns:%d' % min(len(n.known), 6)))
            for s in n.known: tl += self.sigtok.get(s, [])
            if i in frontier: tl.append(F.hs('FR'))
            else: tl += [F.hs('op:' + str(n.op)), F.hs('nk:%d' % min(n.nk, 5))]
            tl = tl[:F.T_MAX]; toks[k, :len(tl)] = tl
        v.toks = toks
        v.par = np.array([pos.get(nodes[i].par, -1) if nodes[i].par >= 0 else -1 for i in present])
        v.uses_edges = [(pos[i], pos[u]) for i in present if i not in frontier for u in nodes[i].uses if u in pos]
        v.roots_pos = [pos[r] for r in present if nodes[r].par < 0]
        v.lev = np.array([lev[i] for i in present])
        return v

def propose(P, V, h, ks, rej, leaf_dead, nodes_idx, m):
    hs_ = h[ks]
    pn = M.softmax_rows(hs_ @ P['Wnk'] + P['bnk']); pc = M.softmax_rows(hs_ @ P['Wcut'] + P['bcut']); pr = M.softmax_rows(hs_ @ P['Wreal'] + P['breal'])
    no = pc.shape[1]; out = []
    for a, k in enumerate(ks):
        S = np.zeros((6, no), np.float32); S[0] = pn[a, 0] * pr[a]
        for nk in range(1, 6): S[nk] = pn[a, nk] * pc[a]
        for (nk, o) in rej.get(nodes_idx[a], ()): S[nk, o] = -1
        if leaf_dead.get(nodes_idx[a]): S[0, :] = -1
        fl = np.argsort(-S.ravel())[:m]
        out.append([(int(f // no), int(f % no)) for f in fl if S.ravel()[f] >= 0])
    return out

def child_stm(P, V, h, k, o, nk, j, thr=0.3, top=2):
    z = h[k] @ P['Wc'] + P['Eop'][o] + P['Eslot'][min(j, M.NSLOT - 1)] + P['Enk'][min(nk, 5)] + P['bc1']
    ps = sig_(np.maximum(z, 0) @ P['Wcs'] + P['bcs'])
    order = np.argsort(-ps)[:top]
    return [V.sigs[x] for x in order if ps[x] >= thr]

def run_project(P, cfg, V, sigtok, sigok, srv, parts, seed=0, maxround=30, m=MTRY, maxtry=MAXTRY, sharpen=True, log=None, dec=None):
    t_open = time.time(); pj = Project(srv, V, sigtok, sigok, parts, seed); nodes = pj.nodes
    present = set(pj.roots); frontier = set(pj.roots); gaveup = set(); lev = {i: 0 for i in pj.roots}
    rej = collections.defaultdict(set); leaf_dead = {}
    hist = [dict(round=0, n_view=len(present), time=time.time() - t_open, checks=0, new_acc=0, n_open=len(frontier))]
    st = dict(checks=0, cut_tries=0, cut_ok=0, leaf_tries=0, leaf_ok=0, stm_prop=0, stm_ok=0, child_stm_prop=0, child_stm_ok=0, check_s=0.0, model_s=0.0)
    for r in range(1, maxround + 1):
        op = [i for i in frontier if i not in gaveup]
        if not op: break
        t0 = time.time()
        v = pj.view(present, frontier, lev); h = fwd(P, cfg, v)
        ks = [v.pos[i] for i in op]
        cands = propose(P, V, h, ks, rej, leaf_dead, op, m)
        t1 = time.time(); st['model_s'] += t1 - t0
        newacc = 0; c0 = st['checks']; newkids = []
        for a, i in enumerate(op):
            n = nodes[i]; ok = False
            for (nk, o) in cands[a]:
                st['checks'] += 1
                tc = time.time()
                LS = int(os.environ.get('LEAFS', 0))
                res = srv.call('try', cid=n.cid, nk=nk, op=V.ops[o], ms=(LS if (nk == 0 and LS) else 0))
                if dec is not None and nk == 0 and not res.get('ok'):
                    st['dec_try'] = st.get('dec_try', 0) + 1
                    r2 = dec.realise(srv, n.cid)
                    if r2: res = r2; st['dec_ok'] = st.get('dec_ok', 0) + 1
                if nk == 0 and LS and not res.get('ok'):
                    st['big_try'] = st.get('big_try', 0) + 1
                    res = srv.call('try', cid=n.cid, nk=nk, op=V.ops[o])
                    if res.get('ok'): st['big_ok'] = st.get('big_ok', 0) + 1
                st['check_s'] += time.time() - tc
                if nk == 0: st['leaf_tries'] += 1
                else: st['cut_tries'] += 1
                if res.get('ok'):
                    ok = True; n.state = 'leaf' if nk == 0 else 'cut'; n.nk = nk; n.op = res.get('head') if nk == 0 else V.ops[o]
                    n.uses = [pj.idx['F%d' % u] for u in res.get('uses', []) if ('F%d' % u) in pj.idx]
                    if nk == 0: st['leaf_ok'] += 1
                    if nk > 0 and res.get('src') == 'inv': st['cut_inv'] = st.get('cut_inv', 0) + 1
                    else: st['cut_ok'] += 1
                    frontier.discard(i)
                    for j, kd in enumerate(res.get('kids', [])):
                        fnid = int(n.cid[1:].split('.')[0])
                        ci = pj.new_node(kd['cid'], i, n.level + 1, kd['ty'], fnid)
                        present.add(ci); frontier.add(ci); lev[ci] = 0; nodes[ci].age = 0; newkids.append((ci, i, j, o, nk))
                    break
                else:
                    if nk == 0: leaf_dead[i] = True
                    else: rej[i].add((nk, o))
            if ok: newacc += 1
            else:
                n.tries += 1
                if n.tries >= maxtry: gaveup.add(i)
        # statements of the children the head predicted: verified on the children's tables
        for (ci, pi_, j, o, nk) in newkids:
            want = child_stm(P, V, h, v.pos[pi_], o, nk, j)
            st['child_stm_prop'] += len(want)
            tc = time.time(); ok_ = pj.verify(ci, want); st['check_s'] += time.time() - tc
            st['child_stm_ok'] += len(ok_); nodes[ci].known |= set(ok_)
        # SHARPEN: next statements of every present concept (those the checker can test), kept only if they hold on the table rows
        if sharpen:
            tc = time.time()
            hs_ = h[list(range(v.N))]; sc = sig_(hs_ @ P['Wadd'] + P['badd'])
            items = []
            for k in range(v.N):
                i = v.idx[k]; n = nodes[i]; s_ = sc[k].copy()
                for s in n.known | n.rejsig:
                    if s in V.sig_ix: s_[V.sig_ix[s]] = -1
                for j2, sg in enumerate(V.sigs):
                    if sg not in pj.sigok: s_[j2] = -1
                pick = [int(j) for j in np.nonzero(s_ >= 0.5)[0]]
                if not pick and s_.max() >= 0.2: pick = [int(s_.argmax())]
                if pick: items.append((i, [V.sigs[j] for j in pick]))
            if items:
                rr = srv.call('verifyN', items=[dict(cid=nodes[i].cid, sigs=sg) for i, sg in items])
                for (i, sg), okl in zip(items, rr['res']):
                    st['stm_prop'] += len(sg); st['stm_ok'] += len(okl); nodes[i].known |= set(okl); nodes[i].rejsig |= set(sg) - set(okl)
            st['check_s'] += time.time() - tc
        for i in present:
            nodes[i].age += 1; lev[i] = min(2, nodes[i].age)
        hist.append(dict(round=r, n_view=v.N, n_open=len(op), new_acc=newacc, checks=st['checks'] - c0, time=time.time() - t0))
    if dec is not None:   # final sweep: every concept still open (gave up / never got a leaf try) gets one decoder try
        tc = time.time()
        for i in sorted(frontier):
            n = nodes[i]
            if n.cid in dec.tried: continue
            st['dec_try'] = st.get('dec_try', 0) + 1; st['dec_sweep_try'] = st.get('dec_sweep_try', 0) + 1
            r2 = dec.realise(srv, n.cid)
            if r2:
                st['dec_ok'] = st.get('dec_ok', 0) + 1; st['dec_sweep_ok'] = st.get('dec_sweep_ok', 0) + 1
                n.state = 'leaf'; n.nk = 0; n.op = 'dec'; frontier.discard(i)
        st['check_s'] += time.time() - tc
    if dec is not None and os.environ.get('HARD'):   # E128: hard sweep only on concepts still open: more samples, temperature schedule, more counterexample rounds, capped
        tc = time.time(); hmax = int(os.environ.get('HMAX', 40)); hn = 0
        for i in sorted(frontier):
            if hn >= hmax: break
            n = nodes[i]; hn += 1; st['hard_try'] = st.get('hard_try', 0) + 1
            r2 = dec.realise(srv, n.cid, hard=True)
            if r2:
                st['hard_ok'] = st.get('hard_ok', 0) + 1; n.state = 'leaf'; n.nk = 0; n.op = 'dec'; frontier.discard(i)
        st['check_s'] += time.time() - tc
    fin = srv.call('finish', seed=seed + 1)
    stats = srv.call('stats')
    n_cut = sum(1 for n in nodes if n.state == 'cut'); n_leaf = sum(1 for n in nodes if n.state == 'leaf')
    last = max([h_['round'] for h_ in hist if h_.get('new_acc', 0) > 0] + [0])
    return dict(n_fns=len(pj.fns), n_nodes=len(nodes), n_cut=n_cut, n_leaf=n_leaf, n_open=len([i for i in frontier]), rounds=len(hist) - 1, R_last=last,
                hist=hist, st=st, fin=fin['fns'], wrong=fin['wrong'], srv=stats, total_time=time.time() - t_open)
