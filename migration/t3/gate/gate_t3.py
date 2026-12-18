"""T3 gate run: cp1's gate rules (G1..G7, cp1/gate.py imported read-only) applied to the T3 typed Rust files, judged with t3/gate/judge.mjs (cp1 recordings).
usage: python gate_t3.py [out_json]   (reads out/rejudge_ty1*.json; writes out/GATE_t3.json and prints the table)"""
import json, os, re, sys, glob, collections
sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/cp1'))
import gate as G
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
tmp = HERE + '/tmp/'; os.makedirs(tmp, exist_ok=True)
def snake(n): return re.sub(r'(?<!^)(?=[A-Z])', '_', n).lower().replace('.', '_')
TY = {}
for p in sorted(glob.glob(HERE + '/out/rejudge_ty1.json')) or sorted(glob.glob(HERE + '/out/rejudge_ty1_*.json')):
    TY.update(G.load(p))
res = {}
for k, e in TY.items():
    if e.get('candidate') != 'ok': res[k] = dict(gate=None, why=e.get('reason') or e.get('candidate')); continue
    lib = e['lib']; name = k.split('/', 1)[1]; fk = e['fn']; exe = e['exe']; rs = exe[:-4] + '.rs'
    text = open(rs, encoding='utf8').read(); body = G.extract_fn(text, [snake(name), name])
    build = None
    if e['bad'] == 0 and e['n'] >= 20:
        f = G.rustfmt_ok(rs); c = G.clippy_file(rs, tmp + 'clip.exe'); co = G.compile_file(rs, tmp + 'c.rmeta')
        build = dict(fmt=f[0], clippy=c[0], compile=co, why=('rustfmt --check fails; ' if not f[0] else '') + (('clippy: ' + c[1]) if not c[0] else '') + ('' if co else '; rustc -D warnings fails'))
    g = G.gate_function(lib, fk, body or text, [name], dict(n=e['n'], bad=e['bad'], lock=e['lock']), None, build, 'TESTED')
    res[k] = dict(gate=g, n=e['n'], bad=e['bad'], skipped=e['skipped'])
    print(k, 'GATE-PASS' if g['passed'] else 'fail: ' + ', '.join(r + ':' + v['why'][:60] for r, v in g['rules'].items() if not v['ok']))
passed = [k for k, v in res.items() if v.get('gate') and v['gate']['passed']]
bylib = collections.Counter(k.split('/')[0] for k in passed)
json.dump(res, open(HERE + '/out/GATE_t3.json', 'w'), indent=1)
print('GATE PASSED:', len(passed), dict(bylib))
