"""ck1/dx_verify.py: DX1 enumerator fits (out/dx_out*.jsonl) checked against the REAL function on fresh inputs (same sampler as mkcases)."""
import sys, os, json, glob
sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/ck1/lib')); os.environ.setdefault('W2_VOCAB', (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/w2/data/vocab/vocab_w2.json'))
import realise2 as R2, aimed
from sorts import *
from srv import Srv
A = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/ck1/out/')
its = [json.loads(l) for l in open(A + 'dx_items.jsonl', encoding='utf8')]
res = []
for f in ('dx_out', 'dx_out2'): res += [json.loads(l) for l in open(A + f + '.jsonl')]   # dx_out = items 0..13 , dx_out2 = 14..41 (same order as dx_items)
srv = Srv(); out = []
for d, r in zip(its, res):
    if not r.get('ok'): continue
    expr = json.loads(r['expr']); names = [n for n, _ in d['scope']]; ks = [sk(t) for _, t in d['scope']]
    job = dict(repo=d['repo'], file=d['file'], name=d['name'], sorts=[t for _, t in d['scope']], consts=[]); job['sorts_exact'] = [R2.widen(t) for t in job['sorts']]
    src = aimed.source(d['repo'], d['file'], d['name']) or ''; S, N = aimed.lits(src) if src else ([], [])
    rr = []
    for sd in (7701, 7702, 7703): rr += srv.call('sample', keys=ks, n=500, seed=sd, extra=N, strs=S)['rows']
    rep = srv.call('replay', repo=job['repo'], file=job['file'], name=job['name'], sorts=job['sorts_exact'], consts=[], rows=rr)
    ev = srv.call('eval', names=names, cand=expr, rows=rr)['outs']; bad = 0; n = 0
    for o, v in zip(rep['outs'], ev):
        if o.get('hang') or 'fail' in o: continue
        n += 1; bad += json.dumps(o['v'], sort_keys=True) != json.dumps((v or {}).get('v'), sort_keys=True)
    out.append(dict(lib=d['repo'], name=d['name'], expr=r['expr'][:100], over=r.get('over'), fresh=n, mismatches=bad)); print(out[-1])
json.dump(out, open(A + 'dx_verify.json', 'w'), indent=1); srv.close()
