"""jobs1.py (W1): re-run job for every real item: the reader's job if it has one, else built from the item (repo, file, name, scope types = sorts).
A job is trusted only after REPLAY: the real function re-run on the item's own table inputs gives the table outputs (>= 90% of rows, wire-equal)."""
import json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
def _r1():
    import realise1 as R1; return R1
def job_for(d, jobs):
    if d['group'] in jobs: return jobs[d['group']], 'reader'
    if not d.get('file') or not d.get('name'): return None, 'nofile'
    return dict(repo=d['repo'], file=d['file'], name=d['name'], sorts=[t for _, t in d['scope']], consts=[]), 'built'
def replay_ok(srv, d, job, n=12):
    rows = d['rows'][:n]
    r = srv.call('replay', repo=job['repo'], file=job['file'], name=job['name'], sorts=job['sorts'], consts=job.get('consts', []), rows=[x['in'] for x in rows])
    if r.get('status') != 'ok': return False, r.get('status')
    good = 0
    for x, o in zip(rows, r['outs']):
        if 'v' in o and json.dumps(o['v'], sort_keys=True) == json.dumps(x['out'], sort_keys=True): good += 1
        elif 'fail' in o and isinstance(x['out'], dict) and '$fail' in x['out']: good += 1
    return good >= 0.9 * len(rows), '%d/%d' % (good, len(rows))
if __name__ == '__main__':
    R1 = _r1()
    import random, collections
    from srv import Srv
    from common import *
    voc = load_vocab(); jobs = R1.load_jobs(); srv = Srv(); C = collections.Counter(); ex = []
    items = []
    for l in open(os.path.dirname(HERE) + '/data/real0_train.jsonl', encoding='utf8'):
        d = json.loads(l)
        if R1.prep_item(d, voc): items.append(d)
    random.Random(1).shuffle(items)
    for d in items[:int(sys.argv[1])]:
        job, how = job_for(d, jobs)
        if job is None: C[(how,)] += 1; continue
        ok, why = replay_ok(srv, d, job); C[(how, ok)] += 1
        if not ok and len(ex) < 8: ex.append((d['id'][:70], how, why))
    print(dict(C)); print(*ex, sep='\n'); srv.close()
