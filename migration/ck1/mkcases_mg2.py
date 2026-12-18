"""mg2/mkcases_mg2.py: for every rebuilt function (out/table_rb1.json): out/rust/progs_<lib>.json (programs for the printer) + cases_<lib>.json (FRESH inputs, outputs from the REAL JS function,
every call under the time limit; hang inputs LEFT OUT and counted) AND the M5 check on the checker program itself: program (checker language) vs real JS on the same fresh cases -> out/m5_<name>.json
usage: python mkcases_mg2.py"""
import sys, os, json, re, glob
LIB = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/ck1/lib'); sys.path.insert(0, LIB)
os.environ.setdefault('W2_VOCAB', (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/w2/data/vocab/vocab_w2.json'))
import realise2 as R2, aimed, ck, modlits
import m16lib as L
from sorts import *
from srv import Srv
A = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/ck1/out/')
rows = [e for e in json.load(open(A + 'table_rb1.json')) if e['status'] == 'rebuilt']
NARROW_MEM = ['L<num>', 'L<str>', 'R{a:num,b:str}', 'absent', 'bool', 'null', 'num', 'str']
NARROW = 'U<' + '|'.join(NARROW_MEM) + '>'; UMEM[NARROW] = list(NARROW_MEM)
NR = int(os.environ.get('NRAND', 1500)); srv = Srv(); os.makedirs(A + 'rust', exist_ok=True)
items = {}
for p in glob.glob(A + 'mg1/items_*.jsonl'):
    for l in open(p, encoding='utf8'):
        d = json.loads(l); items[(d['repo'], d['file'], d['name'])] = d
def stem(f): return re.sub(r'[^A-Za-z0-9]+', '_', os.path.splitext(f)[0]).strip('_').lower()
progs = []; cases = {}; stats = {}; m5 = {}
for e in rows:
    d = items[(e['lib'], e['file'], e['name'])]
    job = dict(repo=d['repo'], file=d['file'], name=d['name'], sorts=[t for _, t in d['scope']], consts=[]); job['sorts_exact'] = [R2.widen(t) for t in job['sorts']]
    names = [n for n, _ in d['scope']]; ks = [sk(t) for _, t in d['scope']]; ok = sk(d['out']).replace(ANYKEY, NARROW); kn = [NARROW if k == ANYKEY else k for k in ks]
    src = aimed.source(job['repo'], job['file'], job['name']) or ''; S, N = aimed.lits(src) if src else ([], [])
    rr = []
    for sd in (990101, 990102, 990103): rr += srv.call('sample', keys=kn, n=NR // 3, seed=sd, extra=N, strs=S)['rows']
    a = aimed.build(ks, [x['in'] for x in d['rows']], S, N) or []
    a += aimed.objfield(ks, [x['in'] for x in d['rows']], src)
    _S, _N, _ = modlits.harvest(d['repo'], d['file']); a += ck.aim_rows(ks, [x['in'] for x in d['rows']], _S, _N, src)[:4000]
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
    # M5 on the checker program: program vs real JS on every fresh case
    ev = srv.call('eval', names=names, cand=e['expr'], rows=[c['in'] for c in cs])['outs']; mism = 0; first = None
    for c, o in zip(cs, ev):
        if c.get('fail'): good = (o is None) or (isinstance(o.get('v'), dict) and '$fail' in o['v'])
        else: good = o is not None and json.dumps(o['v'], sort_keys=True) == json.dumps(c['out'], sort_keys=True)
        if not good:
            mism += 1
            if first is None: first = dict(inp=c['in'], real=c.get('out', 'FAIL'), prog=o)
    # CK1 strong check on the final program: other seed, bigger budget, all module literals, rich any-domain, differential fuzzing
    mS, mN, minfo = modlits.harvest(d['repo'], d['file'])
    failmode = any(isinstance(x['out'], dict) and '$fail' in x['out'] for x in d['rows'])
    sc = ck.strong(srv, job, names, kn, e['expr'], [x['in'] for x in d['rows']], mS, mN, src, failmode, seed=424242, budget=int(os.environ.get('CK_BUDGET', 20000)), sorts=job['sorts'])
    cks = {k: sc.get(k) for k in ('n', 'bad', 'badIn', 'badOut', 'richN', 'realDistinct', 'candDistinct', 'candConst', 'candIdent', 'mustChange', 'nsig', 'skipFail')}; cks['first'] = sc['bads'][:3] if sc.get('bads') else None
    m5[uniq] = dict(lib=e['lib'], name=e['name'], cases=len(cs), mismatches=mism, hangs_left_out=hangs, first=first, ck=cks)
    progs.append(dict(name=uniq, group=stem(d['file']), scope=[[n, k] for n, k in zip(names, kn)], out=ok, expr=json.loads(json.dumps(e['expr'])), id=d['id'], how=e.get('how'), lib=d['repo']))
    cases[uniq] = cs; stats[uniq] = dict(lib=d['repo'], cases=len(cs), real_fail=sum(1 for c in cs if c.get('fail')), hangs_left_out=hangs)
    print(uniq, len(cs), 'hangs left out', hangs, 'checker-vs-real mismatches', mism, 'STRONG n', cks['n'], 'bad', cks['bad'], 'rich', cks['richN'], 'distinct real', cks['realDistinct'], flush=True)
for lib in sorted(set(p['lib'] for p in progs)):
    P = [p for p in progs if p['lib'] == lib]
    json.dump(dict(progs=P), open(A + 'rust/progs_%s.json' % lib, 'w'), indent=1)
    json.dump({p['name']: cases[p['name']] for p in P}, open(A + 'rust/cases_%s.json' % lib, 'w'))
json.dump(stats, open(A + 'rust/case_stats.json', 'w'), indent=1); json.dump(m5, open(A + 'm5_checker_vs_real.json', 'w'), indent=1)
srv.close()
print('M5 total cases', sum(v['cases'] for v in m5.values()), 'mismatches', sum(v['mismatches'] for v in m5.values()))
