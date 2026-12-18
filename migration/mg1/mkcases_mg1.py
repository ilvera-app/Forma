"""mg1/mkcases_mg1.py: for every rebuilt function: out/rust/progs_<lib>.json (programs for the printer) + cases_<lib>.json (FRESH inputs, outputs from the REAL JS function,
every call under the time limit; inputs on which the real function never ends are LEFT OUT and counted as `hangs`). Fresh = seeds not used by the realiser.
usage: python mkcases_mg1.py"""
import sys, os, json, re, glob
LIB = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/mg1/lib'); sys.path.insert(0, LIB)
import realise2 as R2, aimed
import m16lib as L
from sorts import *
from srv import Srv
sys.argv = [sys.argv[0]]
exec(open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/mg1/report_mg1.py')).read().split("T = {m: build(m)")[0].replace("print(", "(lambda *a, **k: None)("))   # reuse rank/load_best/build
A = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/mg1/out/')
rows = build('mg1')
NARROW_MEM = ['L<num>', 'L<str>', 'R{a:num,b:str}', 'absent', 'bool', 'null', 'num', 'str']
NARROW = 'U<' + '|'.join(NARROW_MEM) + '>'; UMEM[NARROW] = list(NARROW_MEM)
NR = int(os.environ.get('NRAND', 1500)); srv = Srv(); os.makedirs(A + 'rust', exist_ok=True)
items = {}
for p in glob.glob(A + 'mg1/items_*.jsonl'):
    for l in open(p, encoding='utf8'):
        d = json.loads(l); items[(d['repo'], d['file'], d['name'])] = d
def stem(f): return re.sub(r'[^A-Za-z0-9]+', '_', os.path.splitext(f)[0]).strip('_').lower()
progs = []; cases = {}; stats = {}
reb = [e for e in rows if e['status'] == 'rebuilt']
# callees first (so printer ids exist)
reb.sort(key=lambda e: (e['lib'], bool(e.get('uses_call'))))
ids = {}
for e in reb:
    d = items[(e['lib'], e['file'], e['name'])]
    job = dict(repo=d['repo'], file=d['file'], name=d['name'], sorts=[t for _, t in d['scope']], consts=[]); job['sorts_exact'] = [R2.widen(t) for t in job['sorts']]
    names = [n for n, _ in d['scope']]; ks = [sk(t) for _, t in d['scope']]; ok = sk(d['out']).replace(ANYKEY, NARROW); kn = [NARROW if k == ANYKEY else k for k in ks]
    src = aimed.source(job['repo'], job['file'], job['name']) or ''; S, N = aimed.lits(src) if src else ([], [])
    rr = []
    for sd in (990101, 990102, 990103): rr += srv.call('sample', keys=kn, n=NR // 3, seed=sd, extra=N, strs=S)['rows']
    a = aimed.build(ks, [x['in'] for x in d['rows']], S, N) or []
    def inside(row):
        try: return all(inkey(L.dec(v), k) for v, k in zip(row, kn))
        except Exception: return False
    rr += [x for x in a if inside(x)]
    try:
        m = srv.call('mutate', repo=job['repo'], file=job['file'], name=job['name'], sorts=job['sorts_exact'], consts=[], names=names, rows=[x['in'] for x in d['rows']], strs=[s for s in S if len(s) <= 24], nums=[x for x in N if abs(x) < 1e15], seed=99, nbase=10, budget=2500)
        if m.get('status') == 'ok': rr += [x['in'] for x in m['rows'] if inside(x['in'])]
    except Exception: pass
    seen = set(); rq = []
    for x in rr:
        k = json.dumps(x, sort_keys=True)
        if k not in seen: seen.add(k); rq.append(x)
    rep = srv.call('replay', repo=job['repo'], file=job['file'], name=job['name'], sorts=job['sorts_exact'], consts=[], rows=rq)
    cs = []; hangs = 0
    for x, o in zip(rq, rep['outs']):
        if o.get('hang'): hangs += 1; continue
        cs.append(dict(**{'in': x}, fail=1) if 'fail' in o else dict(**{'in': x}, out=o['v']))
    uniq = re.sub(r'[^A-Za-z0-9_]', '_', e['name']); uniq = uniq if uniq not in cases else uniq + '_' + str(len(cases))
    ids['%s@%s' % (e['name'], e['file'])] = len(progs) + 1
    expr = json.loads(json.dumps(e['expr']))
    def fixcall(x):
        if isinstance(x, list):
            if x and x[0] == 'call' and isinstance(x[1], str): x[1] = ids[x[1]]
            for y in x: fixcall(y)
    fixcall(expr)
    progs.append(dict(name=uniq, group=stem(d['file']), scope=[[n, k] for n, k in zip(names, kn)], out=ok, expr=expr, id=d['id'], how=e.get('how'), lib=d['repo']))
    cases[uniq] = cs; stats[uniq] = dict(lib=d['repo'], cases=len(cs), real_fail=sum(1 for c in cs if c.get('fail')), hangs_left_out=hangs)
    print(uniq, len(cs), 'hangs left out', hangs, flush=True)
for lib in sorted(set(p['lib'] for p in progs)):
    P = [p for p in progs if p['lib'] == lib]
    json.dump(dict(progs=P), open(A + 'rust/progs_%s.json' % lib, 'w'), indent=1)
    json.dump({p['name']: cases[p['name']] for p in P}, open(A + 'rust/cases_%s.json' % lib, 'w'))
json.dump(stats, open(A + 'rust/case_stats.json', 'w'), indent=1)
srv.close()
