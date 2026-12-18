"""ck1/hand_extra.py: HAND CHECK with inputs chosen by reading the JS (not random): program vs real JS."""
import sys, json
sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/ck1/lib'))
import realise2 as R2
from srv import Srv
T = json.load(open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/ck1/out/table_final.json')))
items = {}
import glob
for p in glob.glob((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/ck1/out/mg1/items_*.jsonl')):
    for l in open(p, encoding='utf8'):
        d = json.loads(l); items[(d['repo'], d['file'], d['name'])] = d
STR = ['', ':', '~0', '~1', 'a~1b', 'a~0b~1', '~', ' a\t', 'a\n', '\t', '  ', 'a b ', '__proto__', 'constructor', 'prototype', 'x', '*', 'X', 'x ', '1.2.3', '1.2', '😀', 'ab😀']
srv = Srv()
want = sys.argv[1:]
for e in T:
    if e['status'] != 'rebuilt' or e['name'] not in want: continue
    d = items[(e['lib'], e['file'], e['name'])]; names = [n for n, _ in d['scope']]
    job = dict(repo=d['repo'], file=d['file'], name=d['name'], sorts=[t for _, t in d['scope']], consts=[]); job['sorts_exact'] = [R2.widen(t) for t in job['sorts']]
    rows = []
    for s in STR:
        rows.append([s if t == 'str' else ({'$rec': {}} if isinstance(t, dict) else s) for _, t in d['scope']])
    rep = srv.call('replay', repo=job['repo'], file=job['file'], name=job['name'], sorts=job['sorts_exact'], consts=[], rows=rows)
    ev = srv.call('eval', names=names, cand=e['expr'], rows=rows)['outs']
    bad = 0
    for r, o, v in zip(rows, rep['outs'], ev):
        ok = (json.dumps(o.get('v'), sort_keys=True) == json.dumps((v or {}).get('v'), sort_keys=True)) if 'fail' not in o else (v is None or '$fail' in json.dumps(v))
        if not ok: bad += 1; print('  MISMATCH', e['name'], json.dumps(r)[:60], 'real', json.dumps(o)[:60], 'prog', json.dumps(v)[:60])
    print(e['name'], 'hand inputs', len(rows), 'mismatches', bad)
srv.close()
