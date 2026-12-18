"""PR5 random plants inside the TARGET function only (pv4's plant mode also mutates printed helpers, which only gives parse errors).
usage: python pr5/tools/plant5.py LIB NAME K [SEED] -> pr5/out/plant5.log (one line per plant: operator, site, verdict).
Operators: == <-> !=, < <-> <=, > <-> >=, && <-> ||, + <-> -, literal x_f64 -> x+1, swap of the two branches of an if/else is not used."""
import sys, os, re, random, subprocess, json, hashlib
AI = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/')
sys.path.insert(0, AI + 'e2e')
from pv_pr3 import _fn_text
lib, name, K = sys.argv[1], sys.argv[2], int(sys.argv[3]); rnd = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 5)
R = {r['key']: r for r in json.load(open(AI + 't4/ty1/out/results.json', encoding='utf8'))}
base = AI + 'pr5/tmp/pf_%s_%s.rs' % (lib, re.sub('[^0-9A-Za-z]', '_', name))
src = open(base, encoding='utf8').read()
root = re.sub(r'(?<=[a-z0-9])(?=[A-Z])', '_', re.sub(r'[^\w]', '_', name)).lower()
fn = _fn_text(src, root) or _fn_text(src, root + '_')
assert fn, root
OPS = [(r'==', '!='), (r'!=', '=='), (r'(?<![<-])<(?![=<])', '<='), (r'<=', '<'), (r'(?<![->=])>(?![=>])', '>='), (r'>=', '>'), (r'&&', '||'), (r'\|\|', '&&'), (r'(?<=\s)\+(?=\s)', '-'), (r'(?<=\s)-(?=\s)', '+')]
sites = []
for pat, rep in OPS:
    for m in re.finditer(pat, fn):
        if fn[:m.start()].count('"') % 2 == 0: sites.append((m.start(), m.end(), rep, fn[m.start():m.end()]))
for m in re.finditer(r'(?<![\w.])(\d+)\.(\d+)_f64', fn):
    v = float(m.group(1) + '.' + m.group(2)); sites.append((m.start(), m.end(), repr(v + 1) + '_f64', m.group(0)))
rnd.shuffle(sites)
out = open(AI + 'pr5/out/plant5.log', 'a', encoding='utf8')
for i, (a, b, rep, old) in enumerate(sites[:K]):
    fn2 = fn[:a] + rep + fn[b:]
    pf = AI + 'pr5/tmp/plant_%s_%d.rs' % (re.sub(r'\W', '_', name), i)
    open(pf, 'w', encoding='utf8').write(src.replace(fn, fn2))
    p = subprocess.run([sys.executable, AI + 'pr5/tools/prove1.py', lib, name, pf], capture_output=True, text=True, timeout=2600)
    v = next((l for l in p.stdout.splitlines() if l.startswith('P2RESULT')), 'P2RESULT none')
    line = '%s/%s plant%d %r->%r at %d: %s' % (lib, name, i, old, rep, a, v[:260])
    print(line, flush=True); out.write(line + '\n'); out.flush()
