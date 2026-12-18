"""Bounded (primitive-inputs-only) proofs: re-test them with primitive inputs only (their stated domain). Writes out/prim_recheck.json"""
import json, glob, subprocess
D = json.load(open('data/terms.json', encoding='utf-8'))
jobs = []; keys = []
for p in sorted(glob.glob('data/out/all_*.json')):
    r = json.load(open(p, encoding='utf-8')); i = r['i']
    if r['A']['status'] != 'ok': continue
    from transform import simplify_fn, enumerate_variants, MUT, UNSAFE
    import random
    fnA = D['funcs'][i]['fn']
    variants = []
    fnS = simplify_fn(fnA)
    if fnS != fnA: variants.append(fnS)
    mv = enumerate_variants(fnA, MUT, 'mut', per_rule=1, seed=100 + i); random.Random(i).shuffle(mv); variants += [m['fn'] for m in mv[:4]]
    uv = enumerate_variants(fnA, UNSAFE, 'unsafe', per_rule=1, seed=i); random.Random(i + 1).shuffle(uv); variants += [m['fn'] for m in uv[:3]]
    for vi, v in enumerate(r['variants']):
        if v.get('status') == 'equal' and v.get('domain') == 'prim':
            jobs.append({'id': v['id'], 'i': i, 'fnB': variants[vi], 'witnesses': [], 'nrand': 1500, 'primOnly': True}); keys.append(v['id'])
json.dump(jobs, open('data/out/prim_jobs.json', 'w'))
print(len(jobs), 'bounded-prim variants')
subprocess.run(['node', 'recheck.mjs', 'data/out/prim_jobs.json', 'data/out/prim_rc.json'], timeout=1500)
rc = {r['id']: r for r in json.load(open('data/out/prim_rc.json'))}
out = {k: (rc[k].get('rand') or {}) for k in keys if k in rc}
json.dump(out, open('out/prim_recheck.json', 'w'), indent=1)
bad = {k: v for k, v in out.items() if v.get('diff', 0) > 0}
print('prim-only tests:', sum(v.get('n', 0) for v in out.values()), 'inputs; differences in prim domain:', len(bad), bad)
