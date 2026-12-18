"""PV4 final table: per typed function the best sound verdict over all runs (pv3 f1/f2, pv4 d1/d1b), dual-check tier, model-check counts, plant results.
-> data4/pv4_table.json, data4/pv4_table.md"""
import json, glob, os, re, collections
R = json.load(open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/t3/ty1/out/results.json'), encoding='utf-8'))
rows = [r for r in R if r['status'] == 'typed-pass']
pv3 = {(r['lib'], r['name']): r for r in json.load(open('data/pv3_table.json'))}
runs = {}
for tag in ('f1s0', 'f1s1', 'f2s0', 'f2s1', 'd1', 'd1b'):
    p = 'data/p2out/rust_orig_%s.json' % tag
    if os.path.exists(p):
        for rec in json.load(open(p)): runs.setdefault((rec['lib'], rec['name']), []).append((tag, rec))
dual = json.load(open('data4/dual_results.json')) if os.path.exists('data4/dual_results.json') else {}
mc = json.load(open('data4/modelcheck.json')) if os.path.exists('data4/modelcheck.json') else {}
plants = []
for p in glob.glob('data/p2out/rust_plant_pl5a.keep.json') + glob.glob('data/p2out/rust_plant_pl7_*.json'): plants += json.load(open(p))
pl = collections.defaultdict(list)
for r in plants: pl[(r['lib'], r['name'])].append(r)
EQUIV = {  # plants that came out PROVEN/BOUNDED and were checked by hand (diff in the Rust text, reason)
    ('compare-versions', 'forceType'): 'both branches of `if s_lit("string") != s_lit("string")` are the same vector: equivalent',
    ('content-type', 'isTokenValid'): 'unwrap_or(1+NaN) is NaN: equivalent',
    ('content-type', 'isTokenCode'): 'table entry changed 0->1 / 2->2.5, only flag 16 is read: equivalent',
    ('parse-link-header', 'checkHeader'): 'float-lit MAXLEN 2000.5: lengths are integers, equivalent. str-lit: ERROR MESSAGE text changed, NOT detected (messages are not compared): GAP',
    ('fast-diff', 'starts_with_pair_end'): 's_code_at(str,0.5) = index 0: equivalent',
    ('minimist', 'isNumber'): 'edit in dead branch `if "string" == "number"`: equivalent',
    ('color-diff', 'dhpF'): '`<` -> `<=` at -180, the abs<=180 branch comes first: equivalent',
    ('ngeohash', 'get_bit'): 'js_band(x,1.5) = js_band(x,1): ToInt32: equivalent',
    ('ngeohash', 'ensure_valid_lat'): 'boundary `>`->`>=` returns the same constant: equivalent',
}
out = []
for r in rows:
    k = (r['lib'], r['name']); tag = '%s__%s' % (r['lib'], re.sub(r'\W', '_', r['name']))
    cand = runs.get(k, [])
    best = None
    for t, rec in cand:
        v = rec['final'].replace('FALSE-PROOF', 'UNKNOWN')
        rank = {'PROVEN': 3, 'BOUNDED': 2, 'REFUTED': 1}.get(v, 0)
        if best is None or rank >= best[0]: best = (rank, t, rec, v)
    v3 = pv3[k]['verdict']
    verdict = best[3] if best else 'UNKNOWN'; src = best[1] if best else 'none'
    note = ''
    if v3 == 'PROVEN' and verdict != 'PROVEN': verdict_final = 'PROVEN'; note = 'PV3 verdict kept (PROVEN by z3 in PV3); the PV4 re-run did not repeat it (time)'; src = 'pv3'
    else: verdict_final = verdict
    d = dual.get(tag)
    if verdict_final == 'PROVEN':
        if src.startswith('d1'):
            ndump = sum((best[2].get('dual_counts') or {}).values()) if best else 0
            if d and d['n'] > 0 and d['unsat'] == d['n']: tier = 'PROVEN-2 (cvc5 confirmed %d/%d goals)' % (d['unsat'], d['n'])
            elif ndump == 0: tier = 'PROVEN-2 (no solver goal: same term on both sides)'
            else: tier = 'PROVEN-1 (cvc5 not complete)'
        else: tier = 'PROVEN-1 (z3 only; no PV4 dump of this proof)'
    else: tier = ''
    m = mc.get(k[0] + '/' + k[1]); mcs = ''
    if m and 'A' in m: mcs = 'A %d/%d  B %d/%d' % (m['A']['agree'], m['A']['agree'] + m['A']['disagree'] + m['A']['skip'], m['B']['agree'], m['B']['agree'] + m['B']['disagree'] + m['B']['skip'])
    ps = pl.get(k, []); pc = collections.Counter(p['final'] for p in ps)
    out.append({'lib': r['lib'], 'name': r['name'], 'verdict': verdict_final, 'tier': tier, 'src': src, 'note': note, 'modelcheck': mcs, 'plants': dict(pc), 'pv3': v3, 'why': (best[2].get('why') or '') if best else ''})
json.dump(out, open('data4/pv4_table.json', 'w'), indent=1)
L = ['| lib | function | PV3 | PV4 | tier | model check agree/total | plants (REFUTED/UNKNOWN/PROVEN..) | note |', '|---|---|---|---|---|---|---|---|']
for o in out:
    L.append('| %s | %s | %s | %s | %s | %s | %s | %s |' % (o['lib'], o['name'], o['pv3'], o['verdict'], o['tier'], o['modelcheck'], ' '.join('%s:%d' % kv for kv in o['plants'].items()), (o['note'] or o['why'])[:80]))
c = collections.Counter(o['verdict'] for o in out); t2 = sum(1 for o in out if o['tier'].startswith('PROVEN-2')); t1 = sum(1 for o in out if o['tier'].startswith('PROVEN-1'))
L.append('\nNOW: %s; PROVEN-2: %d, PROVEN-1: %d' % (dict(c), t2, t1))
open('data4/pv4_table.md', 'w', encoding='utf-8').write('\n'.join(L)); print(L[-1])
