"""mg1/run_mg1.py: realise2 (best net mg2/runs/' + os.environ.get('MG2NET','mg2_net') + '.pt, copied lib in mg2/lib) on every MG1 READ item. Writes mg1/out/<mode>/realise_<tag>.jsonl
usage: python run_mg1.py MODE TAG [RK RHR SEED]   env: LIBS=a,b  ONLY_FROM=file  MAXRR=n"""
import sys, os, json, time
LIB = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/rb1/lib'); sys.path.insert(0, LIB)
import realise2 as R2
from common import idle
from srv import Srv
import jobs1
mode = sys.argv[1]; tag = sys.argv[2]; RK = int(sys.argv[3]) if len(sys.argv) > 3 else 600; RHR = int(sys.argv[4]) if len(sys.argv) > 4 else 10; seed = int(sys.argv[5]) if len(sys.argv) > 5 else 3
LIBS = (os.environ.get('LIBS') or ','.join(l['name'] for l in json.load(open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/rb1/libs.json')))['libs'])).split(',')
O = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/rb1/out/%s/') % mode
idle(); R = R2.Realiser((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/mg2/runs/') + os.environ.get('MG2NET','mg2_net') + '.pt', K=RK, HR=RHR, seed=seed)
MAXRR = int(os.environ.get('MAXRR', 2)); ONLY = set()
if os.environ.get('ONLY_FROM'):
    for l in open(os.environ['ONLY_FROM'], encoding='utf8'):
        r = json.loads(l)
        if r['status'] in ('refuted', 'lost_after_cex', 'open'): ONLY.add(r['id'])
SKIP=set()
import glob
for fn in glob.glob(O+'realise_*.jsonl'):
    for l in open(fn,encoding='utf8'):
        try: SKIP.add(json.loads(l)['id'])
        except Exception: pass
if not os.environ.get('NOSKIP'): pass
else: SKIP=set()
outp = O + 'realise_%s.jsonl' % tag
f = open(outp, 'w', encoding='utf8'); t0 = time.time()
items = []
for L in LIBS:
    p = O + 'items_%s.jsonl' % L
    if os.path.exists(p): items += [json.loads(l) for l in open(p, encoding='utf8')]
ONLYN = set(x for x in os.environ.get('ONLY_NAMES', '').split(',') if x)
for d in items:
    if d['id'] in SKIP: continue
    if ONLY and d['id'] not in ONLY: continue
    if ONLYN and d['name'] not in ONLYN: continue
    pi = R2.prep_item(d, R.voc)
    base = dict(id=d['id'], repo=d['repo'], name=d.get('name'), kind=d['kind'], nrows=len(d['rows']), dep=d['id'].startswith('mg1dep'))
    if pi is None:
        why = 'unsupported type or too few usable rows (scope %s -> out %s)' % (json.dumps(d['scope'])[:120], json.dumps(d['out'])[:60])
        f.write(json.dumps(dict(base, status='not-in-language', why=why)) + '\n'); f.flush(); continue
    job = dict(repo=d['repo'], file=d['file'], name=d['name'], sorts=[t for _, t in d['scope']], consts=[])
    job['sorts_exact'] = [R2.widen(t) for t in job['sorts']]
    try: okj, why = jobs1.replay_ok(R.srv, d, job)
    except Exception: okj, why = False, 'err'
    if not okj:
        f.write(json.dumps(dict(base, status='nojob', why='replay of the table failed: ' + str(why))) + '\n'); f.flush(); continue
    try: r = R.realise(d, job, pi, max_rerun=MAXRR)
    except Exception as e:
        r = dict(id=d['id'], status='error', why=str(e)[:100]); R.close(); R.srv = Srv()
    r.update(base); r['scope'] = d['scope']; r['out_t'] = d['out']
    f.write(json.dumps(r) + '\n'); f.flush(); print(d['id'][-50:], r['status'], round(time.time() - t0), flush=True)
R.close()
