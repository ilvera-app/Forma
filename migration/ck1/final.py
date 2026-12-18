"""ck1/final.py: THE SCORE. Joins table_rb1.json + m5 (checker vs real JS) + per-library Rust results (out/rust/rust_<lib>.json). Writes out/score.json and prints the tables."""
import json, os, re, collections, glob
A = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/ck1/out/')
T = json.load(open(A + 'table_rb1.json')); m5 = json.load(open(A + 'm5_checker_vs_real.json')) if os.path.exists(A + 'm5_checker_vs_real.json') else {}
rust = {}
for p in glob.glob(A + 'rust/rust_*.json'):
    r = json.load(open(p)); rust[r['lib']] = r
cs = json.load(open(A + 'rust/case_stats.json')) if os.path.exists(A + 'rust/case_stats.json') else {}
seen = set(); uniq_of = {}
for e in T:
    if e['status'] != 'rebuilt': continue
    u = re.sub(r'[^A-Za-z0-9_]', '_', e['name']); u = u if u not in seen else u + '_' + str(len(seen)); seen.add(u); uniq_of[(e['lib'], e['file'], e['name'])] = u
# NOTE: mkcases names are unique over the 'cases' dict (same order as table order of rebuilt rows)
for e in T:
    e['final'] = 'cant'; e['label'] = None
    if e['status'] == 'rebuilt':
        u = uniq_of[(e['lib'], e['file'], e['name'])]; e['uniq'] = u; m = m5.get(u); R = rust.get(e['lib'])
        e['cases'] = m['cases'] if m else 0; e['hangs_left_out'] = m['hangs_left_out'] if m else 0; e['mism_checker'] = m['mismatches'] if m else None
        if m is None: e['final'] = 'cant'; e['code'] = 'no-fresh-check'; e['why'] = 'no fresh check ran'; continue
        e['rust_printed'] = bool(R and u in R.get('printed', [])); e['mism_rust'] = (R or {}).get('badBy', {}).get(u, 0) if e['rust_printed'] else None
        crate_ok = bool(R and R.get('compileOk') and R.get('clippyOk') and R.get('testsPass') and R.get('runOk'))
        e['crate_ok'] = crate_ok
        e['ck'] = m.get('ck'); ckbad = (m.get('ck') or {}).get('bad', 0) or 0
        if m['mismatches'] > 0 or (e['mism_rust'] or 0) > 0 or ckbad > 0: e['final'] = 'WRONG'; e['wrong_why'] = 'strong check: %s' % json.dumps(((m.get('ck') or {}).get('first') or [None])[0])[:300] if ckbad > 0 else None
        elif e['rust_printed'] and crate_ok: e['final'] = 'rebuilt'; e['label'] = 'tested'
        else: e['final'] = 'checker-only'; e['label'] = 'tested (checker only)'
hw = json.load(open(A + 'hand_wrong.json')) if os.path.exists(A + 'hand_wrong.json') else {}
cases = {}
for p in glob.glob(A + 'rust/cases_*.json'):
    lib = os.path.basename(p)[6:-5]
    for k, v in json.load(open(p)).items(): cases[(lib, k)] = v
for e in T:
    if e['status'] != 'rebuilt' or e['final'] in ('cant', 'WRONG'): continue
    if e['name'] in hw: e['final'] = 'WRONG'; e['wrong_why'] = hw[e['name']]; continue
    cs = cases.get((e['lib'], e['uniq']), []); dist = len({json.dumps(x.get('out', 'FAIL'), sort_keys=True) for x in cs}); e['distinct_out'] = dist
    ckd = (e.get('ck') or {}).get('realDistinct', 0) or 0
    if dist < 2 and ckd >= 2 and not e.get('rust_printed'): e['label'] = 'tested (checker only)'; e['final'] = 'checker-only'; e['distinct_out'] = ckd; continue
    if dist < 2 and ckd >= 2: e['final'] = 'checker-only'; e['label'] = 'tested (checker only; Rust cases were constant)'; e['distinct_out'] = ckd; continue
    if dist < 2: e['final'] = 'cant'; e['code'] = 'constant-on-fresh-inputs'; e['why'] = 'on 1000+ fresh inputs the real function gives ONE value: the program cannot be told from a constant'; e['label'] = None
tot = len(T); fin = collections.Counter(e['final'] for e in T)
pub = [e for e in T if e['public']]
def share(a, n): return '%d of %d (%.1f%%)' % (a, n, 100 * a / n if n else 0)
print('MAIN SCORE (rebuilt = checker AND Rust agree with real JS, 0 mismatch):', share(fin['rebuilt'], tot))
print('checker-only (Rust not printed / crate failed, 0 mismatch):', fin['checker-only'], ' WRONG (mismatch found):', fin['WRONG'])
print('rebuilt in checker (any):', share(fin['rebuilt'] + fin['checker-only'] + fin['WRONG'], tot))
print('PUBLIC API:', share(sum(e['final'] == 'rebuilt' for e in pub), len(pub)))
print('| library | functions | public | rebuilt | checker-only | WRONG | proven |')
for L in sorted({e['lib'] for e in T}, key=lambda x: [e['lib'] for e in T].index(x)):
    a = [e for e in T if e['lib'] == L]
    print('| %s | %d | %d | %d | %d | %d | 0 |' % (L, len(a), sum(e['public'] for e in a), sum(e['final'] == 'rebuilt' for e in a), sum(e['final'] == 'checker-only' for e in a), sum(e['final'] == 'WRONG' for e in a)))
c = collections.Counter(e['code'] for e in T if e['final'] == 'cant'); print("CAN'T (reason -> count):")
for k, v in c.most_common(): print('  ', k, v)
json.dump(dict(total=tot, final=dict(fin), cant=dict(c), public=len(pub)), open(A + 'score.json', 'w'), indent=1); json.dump(T, open(A + 'table_final.json', 'w'), indent=1)
