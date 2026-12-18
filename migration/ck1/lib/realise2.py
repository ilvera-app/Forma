"""realise2.py (W2 = W1 + mutation inputs, failure class, objects, boolean-formula leaf)
(from) realise1.py (W1): table -> program with the W1 decoder. Net sampling (K per round, counterexample rows) + affine leaf + edge split;
then the EXACT check against the REAL function with aimed inputs (literals / regex chars / numbers) + random + counterexample re-runs.
usage: python realise1.py NET OUT.jsonl SET(train|held) SHARD NSHARDS [LIMIT]"""
import sys, os, json, math, random, time, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import m16lib as L
from common import *
from sorts import *
from gen import Sampler
from srv import Srv
import aimed
import ck, modlits
import jobs1
import leafs2

W1 = os.path.dirname(HERE)

class TAdapter:
    def __init__(self, net):
        import torch
        self.net = net.eval(); self.dm = net.dm; self.p = {'Wz': net.Wz.weight.detach().numpy().T.copy()}; self.torch = torch
    def forward_from(self, X, P, idx, mask, train=False, rng=None):
        torch = self.torch
        with torch.no_grad():
            lg = self.net(torch.from_numpy(X), torch.from_numpy(np.ascontiguousarray(P[idx])), torch.from_numpy(mask))
        return lg.numpy(), None

def prep_item(d, voc):
    """data_night item -> dict(ks, ok, rows (inside the sorts), names) or None"""
    if not d['rows'] or len(d['scope']) > 6: return None
    try: ks = [sk(t) for _, t in d['scope']]; ok = sk(d['out'])
    except Unsup: return None
    if not all(k in voc.tid for k in ks + [ok]): return None
    rows = [r for r in d['rows'] if all(inkey(v, k) for v, k in zip(r['in'], ks)) and inkey_out(r['out'], ok)]
    if len(rows) < 8: return None
    nv = sum(1 for r in rows if not isfail(r['out']))
    if nv < 4: return None
    return dict(ks=ks, ok=ok, rows=rows, names=[n for n, _ in d['scope']])

class Realiser:
    def __init__(self, netp, K=300, HR=6, temps=(0.8, 1.2, 1.6), seed=3, vocpath=None):
        import torch, tnet2 as T
        torch.set_num_threads(2)
        self.voc = load_vocab(vocpath)
        tn = T.load(netp, self.voc); self.net = TAdapter(tn); self.S = Sampler(self.voc, self.net)
        self.K = K; self.HR = HR; self.temps = temps; self.seed = seed
        self.srv = Srv(); self.st = dict(dec_calls=0, dec_ok=0, aff_ok=0, edge_ok=0)
    def close(self): self.srv.close()
    def check(self, names, rows, cands, count=False):
        if not cands: return []
        return self.srv.call('check', names=names, rows=rows, cands=cands, count=count)['res']

    def affine(self, names, ks, ok, rows):
        if ok != 'num' or len(rows) < 4: return None
        outs = [r['out'] for r in rows]
        if not all(isinstance(o, (int, float)) and not isinstance(o, bool) for o in outs): return None
        atoms = []
        for ix, (n, k) in enumerate(zip(names, ks)):
            if k == 'num': atoms.append((['var', n], k, ix))
            elif k == 'str': atoms.append((['slen', ['var', n]], k, ix))
            elif k.startswith('L<') and not k.startswith('L<U'): atoms.append((['llen', ['var', n]], k, ix))
        cands = []
        for e, k, ix in atoms:
            xs = []
            for r in rows:
                v = r['in'][ix]
                try: x = v if k == 'num' else len(v)
                except Exception: x = None
                xs.append(x)
            ok_ = [i for i in range(len(rows)) if isinstance(xs[i], (int, float)) and math.isfinite(xs[i]) and abs(xs[i]) < 1e100 and abs(xs[i]) > 1e-100 and isinstance(outs[i], (int, float)) and math.isfinite(outs[i]) and abs(outs[i]) < 1e100]
            if len(ok_) < 3: continue
            i1 = ok_[0]; i2 = next((i for i in ok_ if xs[i] != xs[i1]), None)
            if i2 is None: continue
            A_ = (outs[i2] - outs[i1]) / (xs[i2] - xs[i1])
            if not math.isfinite(A_): continue
            def clean(v): return sorted(set([v] + [float('%.*g' % (d, v)) for d in (6, 9, 12, 14)]))
            for aa in clean(A_):
                B0 = outs[i1] - aa * xs[i1]
                for bb in [0.0] + clean(B0):
                    m = e if aa == 1 else ['neg', e] if aa == -1 else ['mul', e, ['lit', aa]]
                    cands.append(m if bb == 0 else ['add', m, ['lit', bb]])
        for i in range(0, len(cands), 40):
            res = self.check(names, rows, cands[i:i + 40])
            for c, r in zip(cands[i:i + 40], res):
                if r['ok']: return c
        return None

    def decode(self, names, ks, ok, rows, cid, HR=None, K=None, maxcap=60):
        voc = self.voc; scope = list(zip(names, ks))
        rd_rows = [([L.dec(x) for x in r['in']], L.dec(r['out'])) for r in rows]
        n = len(rows); sd = zlib.crc32(cid.encode()) ^ self.seed
        rng = random.Random(sd); nrng = np.random.RandomState(sd % (2 ** 31))
        vis = sorted(rng.sample(range(n), min(6, n))); self.st['dec_calls'] += 1
        for rd in range(HR or self.HR):
            z = L.encode_spec(voc, scope, ok, [], [rd_rows[i] for i in vis])
            cands = self.S.sample(scope, ok, z, K or self.K, self.temps[rd % len(self.temps)], nrng); cands.sort(key=lambda c: -c[1])
            exprs = []; trees = []
            for tr, lp in cands:
                try: exprs.append(L.build(tr, ok, voc, scope, [])); trees.append(tr)
                except Exception: pass
            if not exprs: continue
            r1 = self.check(names, [rows[i] for i in vis], exprs)
            surv = [i for i, x in enumerate(r1) if x['ok']][:maxcap]
            if surv:
                r2 = self.check(names, rows, [exprs[i] for i in surv], count=True)
                for i, x in zip(surv, r2):
                    if x['ok']: self.st['dec_ok'] += 1; return exprs[i], trees[i]
                cnt = {}
                for x in r2:
                    for b in x['bad']: cnt[b] = cnt.get(b, 0) + 1
                for b in sorted(cnt, key=lambda b: -cnt[b])[:4]:
                    if b not in vis: vis.append(b)
                vis.sort()
        return None, None

    def solve_leaf(self, names, ks, ok, rows, cid, HR=None, K=None):
        e = self.affine(names, ks, ok, rows)
        if e is not None: self.st['aff_ok'] += 1; return e, None, 'aff'
        e, tr = self.decode(names, ks, ok, rows, cid, HR, K)
        if e is not None: return e, tr, 'dec'
        return None, None, None

    def edge(self, names, ks, ok, rows, cid):
        n = len(rows)
        if n < 6 or ok not in ('num', 'str', 'bool'): return None
        conds = []
        for nm, k in zip(names, ks):
            v = ['var', nm]
            if k == 'bool': conds += [v, ['not', v]]
            elif k == 'num':
                for c in (0, 1): conds.append(['eq', v, ['lit', c]])
                conds += [['lt', v, ['lit', 0]], ['le', v, ['lit', 0]], ['lt', ['lit', 0], v], ['not', ['eq', v, v]], ['lt', v, ['lit', 1]], ['lt', ['lit', 1], v]]
            elif k == 'str':
                for c in (0, 1): conds.append(['eq', ['slen', v], ['lit', c]])
                conds += [['lt', ['slen', v], ['lit', 2]], ['lt', ['lit', 1], ['slen', v]], ['eq', v, ['lit', '']]]
            elif k.startswith('L<') and not k.startswith('L<U'):
                for c in (0, 1): conds.append(['eq', ['llen', v], ['lit', c]])
                conds += [['lt', ['llen', v], ['lit', 2]], ['lt', ['llen', v], ['lit', 3]]]
            elif k.startswith('U<'):
                for g in ('null', 'absent', 'str', 'num', 'bool'): conds.append(['typeis', g, v])
        if not conds: return None
        cols = self.srv.call('cols', names=names, rows=rows, cands=conds)['cols']
        outs = [json.dumps(r['out'], sort_keys=True) for r in rows]
        seen = set(); opts = []
        for c, col in zip(conds, cols):
            if any(not isinstance(x, bool) for x in col): continue
            key = tuple(col)
            if key in seen: continue
            seen.add(key)
            for pol in (True, False):
                T = [i for i in range(n) if col[i] == pol]; F = [i for i in range(n) if col[i] != pol]
                if len(T) < 1 or len(F) < 4: continue
                if len(set(outs[i] for i in T)) != 1: continue
                if len(set(outs[i] for i in F)) < 2: continue
                v0 = rows[T[0]]['out']
                if isinstance(v0, dict) or isinstance(v0, list): continue
                opts.append((len(T), c if pol else ['not', c], T, F, v0))
        opts.sort(key=lambda o: -o[0])
        for ln, cnd, T, F, v0 in opts[:4]:
            e, tr, how = self.solve_leaf(names, ks, ok, [rows[i] for i in F], cid + '.e', HR=3, K=200)
            if e is None: continue
            full = ['if', cnd, ['lit', v0], e]
            r = self.check(names, rows, [full])
            if r and r[0]['ok']: self.st['edge_ok'] += 1; return full
        return None

    # ---------------------------------------------------------------- W2 leaves
    def dnf_leaf(self, names, ks, ok, rows, S, N):
        """boolean outputs, or two-valued outputs: exact boolean formula over tests of the inputs"""
        n = len(rows)
        outs = [json.dumps(r['out'], sort_keys=True) for r in rows]; vals = sorted(set(outs))
        if len(vals) != 2 or n < 6: return None
        if ok not in ('bool', 'num', 'str'): return None
        conds = leafs2.cond_pool(names, ks, rows, S, N)
        if not conds: return None
        cols = self.srv.call('cols', names=names, rows=rows, cands=conds)['cols']
        lits = leafs2.bits_from_cols(conds, cols, n)
        v1, v0 = (json.loads(vals[0]), json.loads(vals[1]))
        best = None
        for a, b in ((vals[0], vals[1]), (vals[1], vals[0])):
            T = 0
            for i, o in enumerate(outs):
                if o == a: T |= (1 << i)
            g = leafs2.dnf_search(lits, T, n)
            if g is None: continue
            va, vb = json.loads(a), json.loads(b)
            e = g if (ok == 'bool' and va is True and vb is False) else ['not', g] if (ok == 'bool' and va is False and vb is True) else ['if', g, ['lit', va], ['lit', vb]]
            r = self.check(names, rows, [e])
            if r and r[0]['ok'] and (best is None or len(json.dumps(e)) < len(json.dumps(best))): best = e
        return best

    def obj_leaf(self, names, ks, ok, rows, S):
        cands = leafs2.obj_leaf_cands(names, ks, ok, rows, S)
        for i in range(0, len(cands), 40):
            res = self.check(names, rows, cands[i:i + 40])
            for c, r in zip(cands[i:i + 40], res):
                if r['ok']: return c
        return None

    def fail_guard(self, names, ks, rows, S, N):
        """exact test that is True exactly on the rows whose output is a failure"""
        n = len(rows); T = 0
        for i, r in enumerate(rows):
            if isfail(r['out']): T |= (1 << i)
        conds = leafs2.cond_pool(names, ks, rows, S, N)
        cols = self.srv.call('cols', names=names, rows=rows, cands=conds)['cols']
        lits = leafs2.bits_from_cols(conds, cols, n)
        return leafs2.dnf_search(lits, T, n, maxterms=4)

    def fit_value(self, names, ks, ok, rows, cid, S, N):
        e, tr, how = self.solve_leaf(names, ks, ok, rows, cid)
        if e is not None: return e, tr, how
        e = self.obj_leaf(names, ks, ok, rows, S)
        if e is not None: return e, None, 'obj'
        e = self.dnf_leaf(names, ks, ok, rows, S, N)
        if e is not None: return e, None, 'dnf'
        e = self.edge(names, ks, ok, rows, cid)
        if e is not None: return e, None, 'edge'
        return None, None, None

    def fit(self, names, ks, ok, rows, cid, S=(), N=()):
        S = list(S); N = list(N)
        fails = [r for r in rows if isfail(r['out'])]
        if not fails: return self.fit_value(names, ks, ok, rows, cid, S, N)
        vals = [r for r in rows if not isfail(r['out'])]
        e, tr = self.decode(names, ks, ok, rows, cid, HR=3, K=200)        # the net with THROW in its words, all rows
        if e is not None: return e, tr, 'dec-fail'
        g = self.fail_guard(names, ks, rows, S, N)
        if g is None: return None, None, None
        nd = len(set(json.dumps(r['out'], sort_keys=True) for r in vals))
        e, tr, how = self.fit_value(names, ks, ok, vals, cid, S, N) if nd >= 2 else (['lit', vals[0]['out']], None, 'const') if nd == 1 else (None, None, None)
        if e is None: return None, None, None
        full = ['if', g, ['throw'], e]
        r = self.check(names, rows, [full])
        if r and r[0]['ok']: return full, None, 'guard+' + how
        return None, None, None

    def exact(self, job, names, cands, d, ks, seeds=(880011, 880012), n=250, extra=None, failmode=False):
        return self.srv.call('exact', failmode=failmode, repo=job['repo'], file=job['file'], name=job['name'], sorts=job.get('sorts_exact', job['sorts']), consts=job.get('consts', []), names=names, cands=cands, seeds=list(seeds), n=n, inputs=extra or [])

    def mutate_rows(self, job, d, pi, S, N, seed=5, nrows=None):
        """mutation-based inputs: table inputs pushed toward values that change the REAL function's output"""
        try:
            r = self.srv.call('mutate', repo=job['repo'], file=job['file'], name=job['name'], sorts=job.get('sorts_exact', job['sorts']), consts=job.get('consts', []), names=pi['names'],
                              rows=[x['in'] for x in d['rows']], strs=[s for s in S if len(s) <= 24], nums=[x for x in N if abs(x) < 1e15], seed=seed, nbase=10, budget=int(os.environ.get('MUT_BUDGET', 2500)))
        except Exception: return None
        if r.get('status') != 'ok': return None
        return r

    def realise(self, d, job, pi, max_rerun=2):
        t0 = time.time(); names = pi['names']; ks = pi['ks']; ok = pi['ok']; rows = list(pi['rows']); out = dict(id=d['id'], status='open')
        norm = lambda o: '$fail' if isfail(o) else json.dumps(o, sort_keys=True)
        nd = len(set(norm(r['out']) for r in pi['rows'])); out['const'] = nd < 2
        out['has_fail'] = any(isfail(r['out']) for r in rows); failmode = out['has_fail']
        src = aimed.source(job['repo'], job['file'], job['name']) if job else None
        extra = None; S_ = []; N_ = []; mut = None
        if job and src:
            S_, N_ = aimed.lits(src); extra = aimed.build(ks, [r['in'] for r in d['rows']], S_, N_); out['n_aimed'] = len(extra); out['n_lits'] = len(S_)
            if not os.environ.get('MG2_NOOBJ'):
                of = aimed.objfield(ks, [r['in'] for r in d['rows']], src); extra = extra + of; out['n_objfield'] = len(of)
        if job and not os.environ.get('W2_NOMUT'):
            mut = self.mutate_rows(job, d, pi, S_, N_)
            if mut:
                out['mut'] = dict(nIn=mut['nIn'], nCh=mut['nCh'], nFail=mut['nFail'], baseIdent=mut['baseIdent'], nbase=mut['nbase'])
                extra = (extra or []) + [x['in'] for x in mut['rows']]
                mrows = [x for x in mut['rows'] if all(inkey(v, k) for v, k in zip(x['in'], ks)) and inkey_out(x['out'], ok) and (failmode or not isfail(x['out']))]
                seen = set(json.dumps(r['in'], sort_keys=True) for r in rows)
                addm = [x for x in mrows if json.dumps(x['in'], sort_keys=True) not in seen]
                # keep a balanced few: rows whose output is not equal to any input first (kills identity fits), then changed ones, then failure flips
                addm = [{'in': x['in'], 'out': x['out']} for x in addm[:int(os.environ.get('MUT_ADD', 24))]]
                rows = rows + addm; out['n_mut_rows'] = len(addm)
        mS = []; mN = []; ckrows = None
        if job and not os.environ.get('CK_OFF'):
            mS, mN, minfo = modlits.harvest(job['repo'], job['file']); out['ck_lits'] = minfo
            ckrows = ck.aim_rows(ks, [r['in'] for r in d['rows']], mS, mN, src or ''); out['n_ck_aimed'] = len(ckrows)
            extra = (extra or []) + ckrows
        if extra: extra = [x for x in extra if all(inkey(v, k) for v, k in zip(x, ks))]      # MG1: the claim is for the READ's input sorts: aimed / mutation inputs outside them are not used
        nd2 = len(set(norm(r['out']) for r in rows)); out['const_aug'] = nd2 < 2
        for rr in range(max_rerun + 1):
            e, tr, how = self.fit(names, ks, ok, rows, d['id'], S_, N_)
            if e is None: out['status'] = 'open' if rr == 0 else 'lost_after_cex'; break
            out.update(expr=e, how=how, rerun=rr)
            if job is None: out['status'] = 'table-only'; break
            ex = self.exact(job, names, [e], d, ks, extra=extra, failmode=failmode)
            if ex.get('status') != 'ok': out['status'] = 'table-only'; out['exact_status'] = ex.get('status'); break
            r = ex['res'][0]; out['n_fresh'] = r['n']; out['nfail_real'] = r['nfail']; out['ntot'] = r['ntot']
            if r['bad'] == 0 and r['n'] >= 40:
                if os.environ.get('CK_OFF'): out['status'] = 'exact-checked'; break
                sc = ck.strong(self.srv, job, names, ks, e, [x['in'] for x in rows], mS, mN, src or '', failmode, aimed_rows=ckrows, sorts=job.get('sorts'))
                out['strong'] = {k: sc.get(k) for k in ('n', 'bad', 'badIn', 'badOut', 'richN', 'realDistinct', 'candDistinct', 'candConst', 'candIdent', 'mustChange', 'nsig')}
                if sc.get('status') == 'ok' and sc['bad'] == 0: out['status'] = 'exact-checked'; break
                if sc.get('status') != 'ok': out['status'] = 'table-only'; out['exact_status'] = 'strong-' + str(sc.get('status')) + ' ' + str(sc.get('why')); break
                out['status'] = 'refuted'; out['first_bad'] = sc['bads'][0] if sc['bads'] else None; out['refuted_by'] = 'strong-check'
                sb = [b for b in ck.wirebad(sc['bads'], ks) if inkey_out(b['real'], ok) and (failmode or not isfail(b['real']))]
                if not sb: break
                rows = rows + [{'in': b['in'], 'out': b['real']} for b in sb[:8]]; continue
            if r['bad'] == 0: out['status'] = 'table-only'; out['exact_status'] = 'few-inputs'; break
            out['status'] = 'refuted'; out['first_bad'] = r['firstBad']
            bads = [b for b in r.get('bads', []) if all(inkey(v, k) for v, k in zip(b['in'], ks)) and inkey_out(b['out'], ok)]
            if not bads: break
            rows = rows + bads[:8]
        if out['status'] == 'exact-checked' and out.get('expr') is not None and how in ('dec', 'dec-fail'): out['tree'] = L.show(tr)
        out['secs'] = round(time.time() - t0, 2)
        return out

ANY13 = ['num', 'str', 'bool', 'null', 'absent', {'list': 'num'}, {'list': 'str'}, {'rec': [['a', 'num'], ['b', 'str']]}, 'fn', 'cls', 'map', 'set', 'big']
def widen(t):
    if t == 'any': return {'union': ANY13}
    if isinstance(t, dict) and 'list' in t: return {'list': widen(t['list'])}
    return t
def load_jobs():
    jobs = {}
    for j in json.load(open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/data_night/work/filter_jobs.json'), encoding='utf8')):
        jobs[j['id'].split('@')[0]] = dict(repo=j['repo'], file=j['file'], name=j['name'], sorts=j['sorts'], consts=j.get('consts', []))
    return jobs

if __name__ == '__main__':
    net, outp, which, shard, nsh = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
    limit = int(sys.argv[6]) if len(sys.argv) > 6 else 10 ** 9
    idle(); R = Realiser(net, K=int(os.environ.get('RK', 300)), HR=int(os.environ.get('RHR', 6)), seed=int(os.environ.get('RSEED', 3)))
    jobs = load_jobs(); items = []
    for l in open(W1 + '/data/real0_%s.jsonl' % which, encoding='utf8'):
        d = json.loads(l); pi = prep_item(d, R.voc)
        if pi: items.append((d, pi))
    if os.environ.get('W1_SHUFFLE'): random.Random(1).shuffle(items)
    items = [x for i, x in enumerate(items) if i % nsh == shard][:limit]
    done = set()
    if os.path.exists(outp):
        for l in open(outp, encoding='utf8'): done.add(json.loads(l)['id'])
    print('items', len(items), 'done', len(done), flush=True)
    f = open(outp, 'a', encoding='utf8'); t0 = time.time()
    for k, (d, pi) in enumerate(items):
        if d['id'] in done: continue
        job, how = jobs1.job_for(d, jobs)
        if job is not None and how == 'built':
            job['sorts_exact'] = [widen(t) for t in job['sorts']]
        if job is not None:
            try: okj, why = jobs1.replay_ok(R.srv, d, job)
            except Exception: okj, why = False, 'err'
            if not okj: job = None
        if job is None and not os.environ.get('W1_NOJOB_RUN'):
            r = dict(id=d['id'], status='nojob', const=False); r['group'] = d['group']; r['kind'] = d['kind']; r['rerunnable'] = False; r['job'] = how; r['nrows'] = len(pi['rows'])
            f.write(json.dumps(r) + chr(10)); f.flush(); continue
        try: r = R.realise(d, job, pi)
        except Exception as e:
            import traceback; traceback.print_exc(); r = dict(id=d['id'], status='error', why=str(e)[:100]); R.close(); R.srv = Srv()
        r['group'] = d['group']; r['kind'] = d['kind']; r['rerunnable'] = job is not None; r['job'] = how; r['nrows'] = len(pi['rows'])
        f.write(json.dumps(r) + '\n'); f.flush()
        if k % 10 == 0: print(k, len(items), r['status'], round(time.time() - t0), 's', R.st, flush=True)
    R.close()
