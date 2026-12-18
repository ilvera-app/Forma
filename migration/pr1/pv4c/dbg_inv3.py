import lowprio, sys, json, os, time, re, subprocess
from sem import *
import engine, inv, types3 as T
from engine import run_function, Unsupported
from rust3 import rust3_run, parse3
from p2eq import check_equiv2
lib, nm = sys.argv[1], sys.argv[2]
D = json.load(open('data/terms.json', encoding='utf-8')); RES = json.load(open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/t3/ty1/out/results.json'), encoding='utf-8'))
row = next(r for r in RES if r['lib'] == lib and r['name'] == nm and r['status'] == 'typed-pass')
idx = next(k for k, f in enumerate(D['funcs']) if f['lib'] == lib and f['name'] == nm); f = D['funcs'][idx]
text = open('rust/%s__%s.rs' % (lib, re.sub(r'\W', '_', nm)), encoding='utf-8').read()
tt = [T.parse_type(x) for x in row['types']]
pl = T.plans(tt)[0][0]
os.environ['INVDBG'] = '1'
engine.TABLES.clear()
for st_ in D['progs'][f['abs']]:
    if st_[0] == 'const' and st_[1][0] == 'pvar' and st_[2] and st_[2][0] == 'new' and st_[2][1][0] == 'var' and st_[2][1][1] in ('Uint8Array', 'Int8Array', 'Uint16Array', 'Int32Array', 'Float64Array'):
        engine.TABLES[st_[1][1]] = json.loads(subprocess.run(['node', 'tables.mjs', f['abs'], st_[1][1]], capture_output=True, text=True).stdout)
PARSED = parse3(text)
t0 = time.time()
mkA = lambda: run_function(D['progs'][f['abs']], f['fn'], None, bound=4, build=lambda st: pl.build(st, False))
mkB = lambda: rust3_run(text, None, bound=4, parsed=PARSED, build=lambda st: pl.build(st, True))[0]
RA, RB, asm, summ = inv.prove_loops(mkA, mkB, f['fn']['body'], PARSED[0][PARSED[2]]['body'], time.time() + 200, base=list(pl.assume))
print('paths', len(RA['paths']), len(RB['paths']), 'cuts', RA['cuts'], RB['cuts'], round(time.time() - t0, 1))
print(json.dumps(summ, indent=1))
consts = [c for c, _ in pl.leaves]
eq = check_equiv2(RA, RB, consts, assume=list(pl.assume) + asm, ms1=2500, ms2=9000, total_s=60, consts=consts)
print({k: v for k, v in eq.items() if k != 'witnesses'})
