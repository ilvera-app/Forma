"""recheck2.py (W2: fresh seeds + fresh mutation inputs + failmode when the table had throw rows)
from recheck1.py RESULTS.jsonl OUT.json : P6 independent recheck of every exact-checked program with NEW seeds (990001, 990002) + the aimed inputs rebuilt."""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import *
import realise2 as R1, jobs1, aimed
from srv import Srv
res = [json.loads(l) for fn in sys.argv[1].split(',') for l in open(fn, encoding='utf8')]
res = [r for r in res if r['status'] == 'exact-checked']
real = {}
for fn in ('train', 'held'):
    for l in open(os.path.dirname(HERE) + '/data/real0_%s.jsonl' % fn, encoding='utf8'):
        d = json.loads(l); real[d['id']] = d
voc = load_vocab(); jobs = R1.load_jobs(); srv = Srv(); out = []; bad = 0
for r in res:
    d = real[r['id']]; pi = R1.prep_item(d, voc); job, how = jobs1.job_for(d, jobs)
    if how == 'built': job['sorts_exact'] = [R1.widen(t) for t in job['sorts']]
    src = aimed.source(job['repo'], job['file'], job['name']); extra = None
    if src: S, N = aimed.lits(src); extra = aimed.build(pi['ks'], [x['in'] for x in d['rows']][::-1], S, N)
    fm = any(isinstance(rr['out'], dict) and '$fail' in rr['out'] for rr in pi['rows'])
    if src:
        m = R1.Realiser.mutate_rows(type('X', (), dict(srv=srv))(), job, d, pi, S, N, seed=424242)
        if m: extra = (extra or []) + [y['in'] for y in m['rows']]
    x = srv.call('exact', failmode=fm, repo=job['repo'], file=job['file'], name=job['name'], sorts=job.get('sorts_exact', job['sorts']), consts=job.get('consts', []), names=pi['names'], cands=[r['expr']], seeds=[990001, 990002], n=300, inputs=extra or [])
    q = x['res'][0] if x.get('status') == 'ok' else None
    ok = q is not None and q['bad'] == 0
    if not ok: bad += 1
    out.append(dict(id=r['id'], ok=ok, n=q['n'] if q else None, firstBad=q['firstBad'] if q else None))
json.dump(out, open(sys.argv[2], 'w')); print('rechecked', len(res), 'differ', bad)
