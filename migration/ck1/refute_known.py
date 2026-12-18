"""ck1/refute_known.py: PASS_LINES P2. Run the NEW strong check on the OLD wrong programs of rb1 (taken unchanged from out/rb1_baseline/table_final.json)
and print a concrete counterexample for each (real output vs program output). Also runs the old checker (mkcases-style plain exact check without module aimed inputs) for contrast.
usage: python refute_known.py   -> out/refute_known.json"""
import sys, os, json, glob
os.environ.setdefault('W2_VOCAB', (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/w2/data/vocab/vocab_w2.json'))
LIB = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/ck1/lib'); sys.path.insert(0, LIB)
import realise2 as R2, aimed, ck, modlits
from sorts import *
from srv import Srv
A = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/ck1/out/')
T = json.load(open(A + 'rb1_baseline/table_final.json'))
KNOWN = [('fast-diff', 'is_surrogate_pair_end'), ('jsonpointer', 'untilde'), ('word-wrap', 'trimEnd')]
items = {}
for p in glob.glob(A + 'mg1/items_*.jsonl'):
    for l in open(p, encoding='utf8'):
        d = json.loads(l); items[(d['repo'], d['file'], d['name'])] = d
srv = Srv(); res = {}
for lib, name in KNOWN:
    e = [x for x in T if x['lib'] == lib and x['name'] == name and x['status'] == 'rebuilt'][0]
    d = items[(e['lib'], e['file'], e['name'])]; names = [n for n, _ in d['scope']]
    job = dict(repo=d['repo'], file=d['file'], name=d['name'], sorts=[t for _, t in d['scope']], consts=[]); job['sorts_exact'] = [R2.widen(t) for t in job['sorts']]
    ks = [sk(t) for _, t in d['scope']]
    src = aimed.source(job['repo'], job['file'], job['name']) or ''
    S, N, info = modlits.harvest(d['repo'], d['file'])
    failmode = any(isinstance(x['out'], dict) and '$fail' in x['out'] for x in d['rows'])
    sc = ck.strong(srv, job, names, ks, e['expr'], [x['in'] for x in d['rows']], S, N, src, failmode, seed=5, budget=6000, sorts=job['sorts'])
    # contrast: only the old aimed inputs (function-source literals), no module literals, no rich domain, no fuzz
    S0, N0 = aimed.lits(src)
    old_rows = aimed.build(ks, [x['in'] for x in d['rows']], S0, N0)
    old = srv.call('exact', failmode=failmode, repo=job['repo'], file=job['file'], name=job['name'], sorts=job['sorts_exact'], consts=[], names=names, cands=[e['expr']], seeds=[880011, 880012], n=250, inputs=old_rows)['res'][0]
    res[name] = dict(lib=lib, strong_n=sc['n'], strong_bad=sc['bad'], first=sc['bads'][:3], module_literals=info, old_checker_bad=old['bad'], old_checker_n=old['n'], mustChange=sc.get('mustChange'))
    print('%s.%s: OLD checker (function-only aimed inputs) bad=%d of %d | NEW strong check bad=%d of %d, rich inputs %d, module strings %d' % (lib, name, old['bad'], old['n'], sc['bad'], sc['n'], sc['richN'], info['nstr']))
    for b in sc['bads'][:2]: print('    input', json.dumps(b['in'])[:140], '| real', json.dumps(b['real'])[:80], '| program', json.dumps(b['cand'])[:80])
json.dump(res, open(A + 'refute_known.json', 'w'), indent=1)
srv.close()
