"""p8.py: re-check T1's 141 exact-checked programs with the W1 aimed-input exact check (literals, regex chars, numbers). usage: python p8.py OUT.json"""
import sys, os, json, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import *
import realise1 as R1, jobs1, aimed
from srv import Srv
T1 = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/t1/round1_final.jsonl')
res = [json.loads(l) for l in open(T1, encoding='utf8')]; res = [r for r in res if r['status'] == 'exact-checked' and r.get('expr')]
real = {}
for fn in ('train', 'held'):
    for l in open(os.path.dirname(HERE) + '/data/real0_%s.jsonl' % fn, encoding='utf8'):
        d = json.loads(l); real[d['id']] = d
jobs = R1.load_jobs(); srv = Srv(); C = collections.Counter(); out = []
for r in res:
    d = real.get(r['id'])
    if d is None: C['no item'] += 1; continue
    job, how = jobs1.job_for(d, jobs)
    if job is None: C['no job'] += 1; continue
    src = aimed.source(job['repo'], job['file'], job['name']); names = [n for n, _ in d['scope']]
    ks = []
    for _, t in d['scope']:
        try: ks.append(R1.sk(t))
        except Exception: ks.append('str' if t == 'str' else 'num' if t == 'num' else 'bool')
    extra = None; nl = 0
    if src: S, N = aimed.lits(src); nl = len(S); extra = aimed.build(ks, [x['in'] for x in d['rows']], S, N)
    x = srv.call('exact', repo=job['repo'], file=job['file'], name=job['name'], sorts=job.get('sorts', []), consts=job.get('consts', []), names=names, cands=[r['expr']], seeds=[880011, 880012], n=250, inputs=extra or [])
    if x.get('status') != 'ok': C['srv ' + str(x.get('status'))] += 1; continue
    q = x['res'][0]; v = 'REFUTED' if q['bad'] else 'survives'; C[v] += 1; out.append(dict(id=r['id'], v=v, nlits=nl, expr=r['expr'], firstBad=q['firstBad']))
json.dump(out, open(sys.argv[1], 'w')); print(dict(C))
