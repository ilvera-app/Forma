import json, glob, re, difflib, os
from collections import Counter
rows = []
for p in sorted(glob.glob('data/p2out/rust_plant_pl_*.json')): rows += json.load(open(p))
c = Counter(r['final'] for r in rows)
print('plants', len(rows), dict(c))
bad = [r for r in rows if r['final'] in ('PROVEN', 'BOUNDED')]
print('PROVEN/BOUNDED plants (must be equivalent mutants):', len(bad))
for r in bad:
    # find the mutant file: name pattern lib__name_vi.rs in rustbin2 -> compare with original
    base = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/t2/ty1/out/rust/%s__%s.rs') % (r['lib'], re.sub(r'\W', '_', r['name']))
    vi = [i for i, x in enumerate([q for q in rows if q['name'] == r['name']]) if x is r]
    mf = 'data/rustbin2/%s__%s_%d.rs' % (r['lib'], re.sub(r'\W', '_', r['name']), vi[0])
    a = open(base, encoding='utf-8-sig').read().splitlines(); b = open(mf, encoding='utf-8').read().splitlines() if os.path.exists(mf) else []
    d = [l for l in difflib.unified_diff(a, b, lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
    print(r['lib'], r['name'], r['kind'], 'tests-diff', (r.get('tests') or {}).get('diff'), '|', ' '.join(x[:110] for x in d[:2]))
print('REFUTED-by-witness only (tests-diff 0):', sum(1 for r in rows if r['final'] == 'REFUTED' and (r.get('tests') or {}).get('diff') == 0))
print('UNKNOWN plants with tests-diff > 0 (testing sees a difference, prover only UNKNOWN):', sum(1 for r in rows if r['final'] == 'UNKNOWN' and ((r.get('tests') or {}).get('diff') or 0) > 0))
print('UNKNOWN plants total:', sum(1 for r in rows if r['final'] == 'UNKNOWN'))
