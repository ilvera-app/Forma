import lowprio, sys, json, os, time
from sem import *
import engine, inv
from engine import run_function, Unsupported
from rust3 import rust3_run, parse3
from p2eq import check_equiv2
lib, nm = sys.argv[1], sys.argv[2]
D = json.load(open('data/terms.json', encoding='utf-8')); RES = json.load(open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/t2/ty1/out/results.json'), encoding='utf-8'))
row = next(r for r in RES if r['lib'] == lib and r['name'] == nm and r['status'] == 'typed-pass')
idx = next(k for k, f in enumerate(D['funcs']) if f['lib'] == lib and f['name'] == nm); f = D['funcs'][idx]
text = open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/t2/ty1/out/rust/%s__%s.rs') % (lib, nm.replace('.', '_')), encoding='utf-8-sig').read()
assume = []; params = []
for i, t in enumerate(row['types']):
    if t == 'num': params.append(JV.num(Const('p%d' % i, F64)))
    elif t == 'str': params.append(JV.str(Const('p%d' % i, SEQ)))
    elif t == 'bool': params.append(JV.bool(Const('p%d' % i, BoolSort())))
    elif t == 'Option<num>':
        c = Const('p%d' % i, JV); params.append(c); assume.append(Or(JV.is_undef(c), JV.is_num(c)))
os.environ['INVDBG'] = '1'
engine.TABLES.clear()
import subprocess
for st_ in D['progs'][f['abs']]:
    if st_[0] == 'const' and st_[1][0] == 'pvar' and st_[2] and st_[2][0] == 'new' and st_[2][1][0] == 'var' and st_[2][1][1] == 'Uint8Array':
        engine.TABLES[st_[1][1]] = json.loads(subprocess.run(['node', 'tables.mjs', f['abs'], st_[1][1]], capture_output=True, text=True).stdout)
PARSED = parse3(text)
t0 = time.time()
RA, RB, asm, summ = inv.prove_loops(lambda: run_function(D['progs'][f['abs']], f['fn'], params, bound=4), lambda: rust3_run(text, params, bound=4, parsed=PARSED)[0], f['fn']['body'], PARSED[0][PARSED[2]]['body'], time.time() + 200)
print('paths', len(RA['paths']), len(RB['paths']), 'cuts', RA['cuts'], RB['cuts'], round(time.time() - t0, 1))
print(json.dumps(summ, indent=1))
eq = check_equiv2(RA, RB, params, assume=assume + asm, ms1=2500, ms2=9000, total_s=60)
print({k: v for k, v in eq.items() if k != 'witnesses'}, round(time.time() - t0, 1))
