"""PR5 debug: run the official prover call (same as e2e/mind.py prove_glue, layout t3_to_t2_layout) on one typed function.
usage: python pr5/tools/prove1.py LIB NAME [RSFILE]   -> prints P2RESULT (and P2REC with DBG=1). Not used for verdicts."""
import sys, os, json, re, subprocess
AI = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/')
src_m = open(AI + 'e2e/mind.py', encoding='utf8').read()
i = src_m.index('def t3_to_t2_layout'); j = src_m.index('\nGLUE_SHA', i + 10)
g = {'os': os, 're': re, 'AI': AI}; exec(src_m[i:j], g)
lib, name = sys.argv[1], sys.argv[2]
R = {r['key']: r for r in json.load(open(AI + 't4/ty1/out/results.json', encoding='utf8'))}
r = R[lib + '/' + name]
rs = sys.argv[3] if len(sys.argv) > 3 else AI + 't4/ty1/out/rust/' + lib + '__' + re.sub(r'[^\w]', '_', name) + '.rs'
pf = AI + 'pr5/tmp/pf_%s_%s.rs' % (lib, re.sub('[^0-9A-Za-z]', '_', name)); os.makedirs(AI + 'pr5/tmp', exist_ok=True)
open(pf, 'w', encoding='utf8').write(g['t3_to_t2_layout'](open(rs, encoding='utf8').read()))
cfg = json.load(open(AI + 'e2e/config.json'))
env = dict(os.environ, OMP_NUM_THREADS='2', **cfg.get('p2_env', {}))
drv = AI + ('pr4/tools/dbg4.py' if os.environ.get('DBG') else 'pr5/tools/dbg5.py' if os.environ.get('DBG5') else 'e2e/pv_glue.py')
cmd = [sys.executable, drv, 'one', '4', lib, name, pf, json.dumps(r['params']), r['ret']]
p = subprocess.run(cmd, capture_output=True, text=True, timeout=int(os.environ.get('TMO', cfg['p2_timeout_s'])), env=env, creationflags=0x40, encoding='utf8', errors='replace')
for l in (p.stdout or '').splitlines():
    if l.startswith(('P2RESULT', 'P2REC')): print(l[:3000])
if os.environ.get('ERR'): print(p.stderr[-3000:])
subprocess.run(['taskkill', '/F', '/IM', 'one_%s_*' % lib], capture_output=True)
