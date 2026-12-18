"""collect data/p2out/*.json -> out/RESULTS_P2.json + printed tables"""
import json, glob, collections, os
os.makedirs('out', exist_ok=True)
D = json.load(open('data/terms.json', encoding='utf-8'))
libs = []
for f in D['funcs']:
    if f['lib'] not in libs: libs.append(f['lib'])
census = {}
for p in glob.glob('data/census_a*.jsonl'):
    for l in open(p):
        r = json.loads(l); census[r['i']] = r
runs = {}
for i in range(len(D['funcs'])):
    p = 'data/p2out/%d.json' % i
    if os.path.exists(p):
        try: runs[i] = json.load(open(p))
        except Exception: pass
# A support
sup = collections.Counter(); reasons = collections.Counter()
for i, r in census.items():
    sup[r['A']] += 1
    if r['A'] != 'ok': reasons[' '.join(r['why'].split(' ')[:3])] += 1
# restructured (rs) pairs per lib
tab = collections.defaultdict(collections.Counter)
ctl = collections.Counter(); false_proofs = []; escapes = 0; ctl_rows = []
for i, f in enumerate(D['funcs']):
    lib = f['lib']; r = runs.get(i); c = census.get(i, {})
    if c.get('A') != 'ok' and (r is None or r['A']['status'] != 'ok'): tab[lib]['unsupported'] += 1; tab['ALL']['unsupported'] += 1; continue
    if r is None: tab[lib]['not run (time)'] += 1; tab['ALL']['not run (time)'] += 1; continue
    if r['A']['status'] != 'ok': tab[lib]['unsupported'] += 1; tab['ALL']['unsupported'] += 1; continue
    if not r.get('variants') and 'total_secs' not in r: tab[lib]['not run (time)'] += 1; tab['ALL']['not run (time)'] += 1; continue
    rs = [v for v in r['variants'] if v['kind'] in ('rs',)]
    if not r.get('rs_changed'): st = 'no change made'
    elif not rs: st = 'not run (time)'
    else: st = rs[0].get('final', 'UNKNOWN')
    tab[lib][st] += 1; tab['ALL'][st] += 1
    for v in r['variants']:
        if v['kind'] == 'rs' or v.get('final') is None: continue
        ctl['total'] += 1
        td = v.get('truth_diff'); fin = v['final']
        if td is None: ctl['not tested (not run)'] += 1; continue
        if td:
            ctl['truth-different'] += 1
            if fin == 'REFUTED': ctl['refuted with real counterexample'] += 1
            elif fin in ('PROVEN', 'BOUNDED', 'FALSE-PROOF'): ctl['FALSE PROOF'] += 1; false_proofs.append((i, r['name'], v['rule'], fin))
            else: ctl['missed (unknown)'] += 1
            if v.get('escape'): escapes += 1
        else:
            ctl['no difference found by tests'] += 1; ctl['  of these: ' + fin] += 1
    for v in rs:
        if v.get('final') == 'FALSE-PROOF': false_proofs.append((i, r['name'], 'rs', 'FALSE-PROOF'))
mm = collections.Counter()
for i, r in runs.items():
    if r['A']['status'] == 'ok':
        for k in ('n', 'match', 'mismatch', 'undet', 'cut'): mm[k] += r.get('model', {}).get(k, 0)
        mm['funcs'] += 1
# rust
rust = {}
rust['orig'] = []; seen_o = set()
for p in ('data/p2out/rust_orig_part1.json', 'data/p2out/rust_orig_b.json', 'data/p2out/rust_orig_c.json'):
    if os.path.exists(p):
        for r in json.load(open(p)):
            if (r['lib'], r['name']) not in seen_o: seen_o.add((r['lib'], r['name'])); rust['orig'].append(r)
p = 'data/p2out/rust_plant.json'
rust['plant'] = json.load(open(p)) if os.path.exists(p) else []
rtab = collections.defaultdict(collections.Counter)
for r in rust['orig']: rtab[r['lib']][r['final']] += 1; rtab['ALL'][r['final']] += 1
rwhy = collections.Counter((r.get('why') or '')[:50] for r in rust['orig'] if r['final'] == 'UNKNOWN')
rctl = collections.Counter(); rfalse = []
for r in rust['plant']:
    rctl['total'] += 1
    if r.get('why', '').startswith('mutant did not compile'): rctl['did not compile'] += 1; continue
    t = r.get('tests') or {}
    td = (t.get('diff') or 0) > 0 or any(c.get('differ') for c in r.get('confirm', []))
    if td:
        rctl['truth-different'] += 1
        if r['final'] == 'REFUTED': rctl['refuted with real counterexample'] += 1
        elif r['final'] in ('PROVEN', 'BOUNDED', 'FALSE-PROOF'): rctl['FALSE PROOF'] += 1; rfalse.append((r['lib'], r['name'], r['kind']))
        else: rctl['missed (unknown)'] += 1
    elif t: rctl['no difference found by tests'] += 1; rctl['  of these: ' + r['final']] += 1
    else: rctl['not tested (unsupported)'] += 1
for r in rust['orig']:
    if r['final'] == 'FALSE-PROOF': rfalse.append((r['lib'], r['name'], 'orig'))
res = {'support': dict(sup), 'unsupported_reasons': reasons.most_common(), 'table_rs': {k: dict(v) for k, v in tab.items()}, 'control_js': dict(ctl), 'false_proofs_js': false_proofs, 'escapes': escapes,
       'model_check': dict(mm), 'table_rust': {k: dict(v) for k, v in rtab.items()}, 'rust_unknown_reasons': rwhy.most_common(), 'control_rust': dict(rctl), 'false_proofs_rust': rfalse}
json.dump(res, open('out/RESULTS_P2.json', 'w'), indent=1)
print('A supported', dict(sup)); print('reasons', reasons.most_common(14))
print('RS pairs per lib:')
for k in libs + ['ALL']: print('  %-20s' % k, dict(tab[k]))
print('control JS', dict(ctl), 'escapes', escapes, 'false', false_proofs)
print('model', dict(mm))
print('RUST orig per lib:')
for k in sorted(rtab): print('  %-20s' % k, dict(rtab[k]))
print('rust unknown reasons', rwhy.most_common(8))
print('control Rust', dict(rctl), 'false', rfalse)
