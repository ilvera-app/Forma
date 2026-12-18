"""Print the markdown tables for REPORT.md from out/RESULTS.json (run aggregate.py first)."""
import json, collections
R = json.load(open('out/RESULTS.json', encoding='utf-8'))
D = json.load(open('data/terms.json', encoding='utf-8'))
libs = []
for f in D['funcs']:
    if f['lib'] not in libs: libs.append(f['lib'])
cols = ['proven', 'bounded', 'refuted', 'identical', 'unknown', 'not-run', 'FALSE-PROOF']
per_lib_n = collections.Counter(f['lib'] for f in D['funcs'])
rust_by_lib = collections.defaultdict(collections.Counter)
for i, r in R['rust'].items(): rust_by_lib[r['lib']][r['final']] += 1
print('| library | functions | A (original) runs symbolically | original vs simplified: proven | bounded | refuted | same term (no rewrite) | unknown | original vs Rust: proven | bounded | refuted | unknown (21 printed only) |')
print('|---|---|---|---|---|---|---|---|---|---|---|---|')
for lib in libs + ['ALL']:
    c = R['table_simp'].get(lib, {})
    n = per_lib_n[lib] if lib != 'ALL' else len(D['funcs'])
    aok = sum(1 for i, f in R['funcs'].items() if (f['lib'] == lib or lib == 'ALL') and f['A'] == 'ok')
    rc = rust_by_lib[lib] if lib != 'ALL' else collections.Counter(r['final'] for r in R['rust'].values())
    print('| %s | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d |' % (lib, n, aok, c.get('proven', 0), c.get('bounded', 0), c.get('refuted', 0), c.get('identical', 0), c.get('unknown', 0) + c.get('not-run', 0),
          rc.get('PROVEN', 0), rc.get('BOUNDED', 0), rc.get('REFUTED', 0), rc.get('UNKNOWN', 0)))
print()
print('control', json.dumps(R['control']))
print('false proofs', R['false_proofs'])
print('model', R['model_check'], R['model_mismatch_funcs'])
print('unsupported', R['unsupported_reasons'])
print('simp recheck', R['simp_recheck'])
