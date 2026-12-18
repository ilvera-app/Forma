"""debug: python dbg3.py LIB NAME  -> run A and B symbolically on the typed params and print where the two result terms differ"""
import lowprio, sys, json, os, time, re
from sem import *
import engine, types3 as T
from engine import run_function
from rust3 import rust3_run, parse3
lib, nm = sys.argv[1], sys.argv[2]
D = json.load(open('data/terms.json', encoding='utf-8')); RES = json.load(open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/t3/ty1/out/results.json'), encoding='utf-8'))
row = next(r for r in RES if r['lib'] == lib and r['name'] == nm and r['status'] == 'typed-pass')
idx = next(k for k, f in enumerate(D['funcs']) if f['lib'] == lib and f['name'] == nm); f = D['funcs'][idx]
text = open('rust/%s__%s.rs' % (lib, re.sub(r'\W', '_', nm)), encoding='utf-8').read()
tt = [T.parse_type(x) for x in row['types']]
pl = T.plans(tt)[0][0]
RA = run_function(D['progs'][f['abs']], f['fn'], None, bound=4, build=lambda st: pl.build(st, False))
RB = rust3_run(text, None, bound=4, parsed=parse3(text), build=lambda st: pl.build(st, True))[0]
print('paths', len(RA['paths']), len(RB['paths']), 'cuts', RA['cuts'][:2], RB['cuts'][:2])
def walk(a, b, path, out, depth=0):
    """find minimal differing subterms of two snapshots"""
    if a[0] != b[0]: out.append((path, 'kind', a[0], b[0])); return
    if a[0] == 'prim':
        x, y = simplify(a[1]), simplify(b[1])
        if x.eq(y): return
        out.append((path, x, y)); return
    if a[0] in ('arr',):
        for i, (p, q) in enumerate(zip(a[1], b[1])): walk(p, q, path + [i], out)
    if a[0] == 'obj':
        da = {engine.field_snake(k): v for k, v in a[1]}; db = {engine.field_snake(k): v for k, v in b[1]}
        for k in da: walk(da[k], db[k], path + [k], out)
    if a[0] == 'date':
        x, y = simplify(a[1]), simplify(b[1])
        if not x.eq(y): out.append((path, x, y))
for (pa, ka, sa), (pb, kb, sb) in zip(RA['paths'], RB['paths']):
    out = []; walk(sa, sb, [], out)
    for o in out:
        print('DIFF at', o[0]); print(' A:', str(o[1])[:1500]); print(' B:', str(o[2])[:1500])
    print('path ok' if not out else 'path differs')
