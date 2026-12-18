"""mg1/run_pg.py: PROJECT GRAPH on real READ items (MG1 step 4). Callees are built first (results of run_mg1 a/b); a caller whose callee is rebuilt is realised again with
  (1) CALL candidates (['call', callee, args...]; args = parameters of the right sort), (2) CALL atoms added to the boolean-formula leaf (leafs2.cond_pool),
  (3) the usual counterexample reruns. A rebuilt caller is a new rebuilt callee for the next round. PROPOSAL-level design (a few lines), measured only by what it rebuilds.
usage: python run_pg.py MODE TAG REALISE_FILES(comma list)  [RK RHR SEED]"""
import sys, os, json, time, itertools
LIB = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/rb1/lib'); sys.path.insert(0, LIB)
import realise2 as R2, leafs2
from common import idle
from srv import Srv
import jobs1
mode, tag, files = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
RK = int(sys.argv[4]) if len(sys.argv) > 4 else 600; RHR = int(sys.argv[5]) if len(sys.argv) > 5 else 10; seed = int(sys.argv[6]) if len(sys.argv) > 6 else 3
LIBS = (os.environ.get('LIBS') or ','.join(l['name'] for l in json.load(open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/rb1/libs.json')))['libs'])).split(',')
O = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/rb1/out/%s/') % mode
idle()
class PG(R2.Realiser):
    callees = []          # dicts: name, names, ks, ok, expr
    def call_cands(self, names, ks, ok):
        out = []
        for c in self.callees:
            opts = []
            for ck in c['ks']:
                o = [['var', n] for n, k in zip(names, ks) if k == ck]
                if ck == 'num': o += [['slen', ['var', n]] for n, k in zip(names, ks) if k == 'str'] + [['llen', ['var', n]] for n, k in zip(names, ks) if k.startswith('L<')]
                opts.append(o[:6])
            if any(not o for o in opts): continue
            for args in itertools.islice(itertools.product(*opts), 30):
                out.append((c, ['call', c['name']] + list(args)))
        return out
    def fit(self, names, ks, ok, rows, cid, S=(), N=()):
        cc = self.call_cands(names, ks, ok); self.ncand = getattr(self, 'ncand', 0) + len(cc)
        cands = []
        for c, e in cc:
            cands.append(e)
            if c['ok'] == 'bool': cands.append(['not', e])
        for i in range(0, len(cands), 40):
            res = self.check(names, rows, cands[i:i + 40])
            for e, r in zip(cands[i:i + 40], res):
                if r['ok']: return e, None, 'call'
        return super().fit(names, ks, ok, rows, cid, S, N)
R = PG((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/mg2/runs/mg2_net.pt'), K=RK, HR=RHR, seed=seed)
_cp0 = leafs2.cond_pool
def cond_pool(names, ks, rows, S, N):
    base = _cp0(names, ks, rows, S, N)
    atoms = [e for c, e in R.call_cands(names, ks, None) if c['ok'] == 'bool']
    return base + atoms + [['not', a] for a in atoms]
leafs2.cond_pool = cond_pool
items = {}
for L in LIBS:
    p = O + 'items_%s.jsonl' % L
    if os.path.exists(p):
        for l in open(p, encoding='utf8'):
            d = json.loads(l); items[d['id']] = d
best = {}
for fn in files:
    for l in open(O + fn, encoding='utf8'):
        r = json.loads(l); old = best.get(r['id'])
        rk = lambda x: 3 if x['status'] == 'exact-checked' and isinstance(x.get('expr'), list) and x['expr'][0] != 'lit' else 0
        if old is None or rk(r) > rk(old): best[r['id']] = r
rebuilt = {i: r for i, r in best.items() if r['status'] == 'exact-checked' and isinstance(r.get('expr'), list) and r['expr'][0] != 'lit'}
def calleeInfo(i):
    d = items[i]; r = rebuilt[i]; pi = R2.prep_item(d, R.voc)
    return dict(name=d['name'], names=pi['names'], ks=pi['ks'], ok=pi['ok'], expr=r['expr'], id=i, file=d['file'], repo=d['repo'])
outp = O + 'pg_%s.jsonl' % tag; f = open(outp, 'w', encoding='utf8'); t0 = time.time(); done = {}
defs = {}
for rnd in range(4):
    reg = {}                                  # (repo,file,name) -> callee info for every rebuilt function (this round)
    for i in list(rebuilt):
        if i in items: ci = calleeInfo(i); reg[(ci['repo'], ci['file'], ci['name'])] = ci; defs[ci['name']] = dict(names=ci['names'], expr=ci['expr'])
    # a callee name may exist in several files (dequal): defs by name is only used for the callee chosen below; make names unique by file
    todo = []
    for i, d in items.items():
        if i in rebuilt or i in done or d['id'].startswith('mg1dep'): continue
        cl = [c for c in d.get('calls', []) if (d['repo'], d['file'], c) in reg]
        if cl: todo.append((d, cl))
    if not todo: break
    print('round', rnd, 'callers with a rebuilt callee:', len(todo), flush=True)
    for d, cl in todo:
        R.callees = [dict(reg[(d['repo'], d['file'], c)], name='%s@%s' % (c, d['file'])) for c in cl]
        R.srv.call('defs', defs={'%s@%s' % (c, d['file']): dict(names=reg[(d['repo'], d['file'], c)]['names'], expr=reg[(d['repo'], d['file'], c)]['expr']) for c in cl})
        pi = R2.prep_item(d, R.voc)
        if pi is None: done[d['id']] = 1; continue
        job = dict(repo=d['repo'], file=d['file'], name=d['name'], sorts=[t for _, t in d['scope']], consts=[]); job['sorts_exact'] = [R2.widen(t) for t in job['sorts']]
        R.ncand = 0
        try: r = R.realise(d, job, pi, max_rerun=int(os.environ.get('MAXRR', 4)))
        except Exception as e: r = dict(id=d['id'], status='error', why=str(e)[:100]); R.close(); R.srv = Srv()
        r.update(id=d['id'], repo=d['repo'], name=d['name'], callees=cl, n_call_cands=R.ncand, uses_call=('"call"' in json.dumps(r.get('expr'))), scope=d['scope'], out_t=d['out'], round=rnd)
        f.write(json.dumps(r) + '\n'); f.flush(); done[d['id']] = 1
        print(d['name'], cl, r['status'], 'call cands', R.ncand, 'uses call', r['uses_call'], round(time.time() - t0), flush=True)
        if r['status'] == 'exact-checked' and isinstance(r.get('expr'), list) and r['expr'][0] != 'lit': rebuilt[d['id']] = r
R.close()
