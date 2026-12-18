import json, glob, sys
from collections import Counter
rows = []
for p in sorted(glob.glob('data/p2out/rust_orig_fin*.json')) + sorted(glob.glob('data/p2out/rust_orig_re*.json')):
    rows += json.load(open(p))
R = json.load(open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/t2/ty1/out/results.json'), encoding='utf-8'))
tp = [(r['lib'], r['name']) for r in R if r['status'] == 'typed-pass']
last = {}
for r in rows: last[(r['lib'], r['name'])] = r        # later files (re*) override
out = []
for k in tp:
    r = last.get(k)
    if r is None: out.append((k, 'NOT-RUN', '')); continue
    why = r.get('why') or r.get('note') or ''
    mode = (r.get('mode') or '')
    out.append((k, r['final'] + (' (loop-invariant)' if mode == 'loop-invariant' else ''), why))
c = Counter(v.split(' ')[0] for _, v, _ in out)
print('TOTAL', len(out), dict(c))
for k, v, why in out: print('%-16s %-22s %-28s %s' % (k[0], k[1], v, why[:90]))
rc = Counter()
for k, v, why in out:
    if v.startswith('UNKNOWN'):
        w = why
        key = 'solver timeout' if 'solver' in w else ('Date/struct/Vec type' if w.startswith('unsupported: type') else w[:60])
        rc[key] += 1
print(rc)
json.dump([{'lib': k[0], 'name': k[1], 'verdict': v, 'why': w} for k, v, w in out], open('data/pv2_table.json', 'w'), indent=1)
