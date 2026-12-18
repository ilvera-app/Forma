"""Collect data/out/*.json into out/RESULTS.json and print the tables used in REPORT.md"""
import json, glob, collections, os
os.makedirs('out', exist_ok=True)
D = json.load(open('data/terms.json', encoding='utf-8'))
libs = []
for f in D['funcs']:
    if f['lib'] not in libs: libs.append(f['lib'])


def load(mode):
    out = {}
    for p in glob.glob('data/out/%s_*.json' % mode):
        try:
            r = json.load(open(p, encoding='utf-8'))
            if r.get('mode') == mode: out[r['i']] = r
        except Exception: pass
    return out


allr = load('all')
model = dict(load('model')); model.update(allr)
simp = {i: {'simp_changed': r.get('simp_changed'), 'variants': [v for v in r.get('variants', []) if v['kind'] == 'simp']} for i, r in allr.items() if r['A']['status'] == 'ok'}
mut = {i: {'name': r['name'], 'variants': [v for v in r.get('variants', []) if v['kind'] == 'mut']} for i, r in allr.items() if r['A']['status'] == 'ok'}
unsafe = {i: {'name': r['name'], 'variants': [v for v in r.get('variants', []) if v['kind'] == 'unsafe']} for i, r in allr.items() if r['A']['status'] == 'ok'}
rust = {}
for p in sorted(glob.glob('data/out/rust_*.json'), key=lambda x: (x.endswith('rust_all.json') is False, x)):
    for r in json.load(open(p, encoding='utf-8')): rust[r['i']] = r

res = {'funcs': {}, 'control': {}, 'rust': rust}
tab = collections.defaultdict(lambda: collections.Counter())
reasons = collections.Counter()
for i, f in enumerate(D['funcs']):
    lib = f['lib']; m = model.get(i)
    rec = {'lib': lib, 'name': f['name']}
    if m is None: rec['A'] = 'not-run'; status = 'not-run'; why = 'not reached in the time budget'
    elif m['A']['status'] != 'ok':
        rec['A'] = 'unsupported'; status = 'unknown'; why = m['A'].get('why', '')
        reasons[why.split(' ')[0] + ' ' + (why.split(' ')[1] if len(why.split(' ')) > 1 else '')] += 1
    else:
        rec['A'] = 'ok'; s = simp.get(i)
        if s is None: status = 'unknown'; why = 'A runs symbolically; variants not run in the time budget'
        elif not s.get('simp_changed'): status = 'identical'; why = 'simplifier made no change'
        else:
            v = s['variants'][0] if s['variants'] else None
            status = (v or {}).get('final', 'UNKNOWN').lower().replace('false-proof', 'FALSE-PROOF'); why = (v or {}).get('why', '')
    rec['simp'] = status; rec['why'] = why
    tab[lib][status] += 1; tab['ALL'][status] += 1
    res['funcs'][i] = rec
res['table_simp'] = {k: dict(v) for k, v in tab.items()}
res['unsupported_reasons'] = reasons.most_common()

# model validation
mt = collections.Counter(); bad = []
for i, m in model.items():
    if m['A']['status'] == 'ok':
        for k in ('n', 'match', 'mismatch', 'undet', 'cut'): mt[k] += m.get('model', {}).get(k, 0)
        mt['funcs'] += 1
        if m.get('model', {}).get('mismatch'): bad.append((i, m['lib'], m['name'], m['model']['mismatch']))
res['model_check'] = dict(mt); res['model_mismatch_funcs'] = bad

# control (planted bugs and unsafe rewrites)
ctl = collections.Counter(); rows = []
for kind, src in (('mut', mut), ('unsafe', unsafe)):
    for i, r in src.items():
        for v in r.get('variants', []):
            fin = v.get('final', 'UNKNOWN'); td = v.get('truth_diff')
            ctl[kind + ':total'] += 1
            if td is None: ctl[kind + ':not-tested'] += 1; continue
            if td:
                ctl[kind + ':truth-different'] += 1
                if fin == 'REFUTED': ctl[kind + ':refuted'] += 1
                elif fin in ('PROVEN', 'BOUNDED', 'FALSE-PROOF'): ctl[kind + ':FALSE-PROOF'] += 1; rows.append((i, r['name'], v['rule'], fin))
                else: ctl[kind + ':missed-unknown'] += 1
            else:
                ctl[kind + ':no-difference-found'] += 1
                ctl[kind + ':no-diff:' + fin] += 1
res['control'] = dict(ctl); res['false_proofs'] = rows
# simp pairs re-check
sp = collections.Counter()
for i, r in simp.items():
    for v in r.get('variants', []):
        rc = (v.get('recheck') or {}).get('rand') or {}
        sp['pairs'] += 1; sp['tests'] += rc.get('n', 0); sp['test_diff'] += rc.get('diff', 0)
res['simp_recheck'] = dict(sp)
rc = collections.Counter()
for i, r in rust.items(): rc[r['final']] += 1
res['table_rust'] = dict(rc)
json.dump(res, open('out/RESULTS.json', 'w'), indent=1)
print('SIMP (original vs simplified) per library:')
for lib in libs + ['ALL']:
    c = tab[lib]; print('%-22s' % lib, dict(c))
print('unsupported reasons', reasons.most_common(25))
print('model check', dict(mt), 'mismatch funcs', bad)
print('control', dict(ctl)); print('false proofs', rows)
print('simp recheck', dict(sp)); print('rust', dict(rc))
