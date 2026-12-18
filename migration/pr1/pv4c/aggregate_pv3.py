"""PV3 table: latest result per typed function over data/p2out/rust_orig*.json (files later in mtime win) -> data/pv3_table.json + data/pv3_table.md
PUBLIC = the function is exported by the library source (export function / module.exports / exports.X)."""
import json, glob, os, re
R = json.load(open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/t3/ty1/out/results.json'), encoding='utf-8'))
rows = [r for r in R if r['status'] == 'typed-pass']
latest = {}
for p in sorted(glob.glob('data/p2out/rust_orig*.json'), key=os.path.getmtime):
    try: d = json.load(open(p))
    except Exception: continue
    for rec in d:
        if rec.get('kind') == 'orig' or 'kind' not in rec: latest[(rec['lib'], rec['name'])] = rec
old = {(x['lib'], x['name']): x for x in json.load(open('data/pv2_table.json'))}


def public_names(lib):
    out = set()
    for p in glob.glob((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/rb1/repos/%s/package/**/*.js') % lib, recursive=True) + glob.glob((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/rb1/repos/%s/package/*.js') % lib):
        if 'node_modules' in p: continue
        try: s = open(p, encoding='utf-8', errors='replace').read()
        except Exception: continue
        for m in re.finditer(r'export\s+(?:async\s+)?(?:function\*?|const|let|var)\s+(\w+)', s): out.add(m.group(1))
        for m in re.finditer(r'(?:module\.)?exports\.(\w+)\s*=', s): out.add(m.group(1))
        for m in re.finditer(r'module\.exports\s*=\s*\{([^}]*)\}', s):
            for w in re.findall(r'(\w+)', m.group(1)): out.add(w)
        for m in re.finditer(r'module\.exports\s*=\s*(\w+)\s*;', s): out.add(m.group(1))
        for m in re.finditer(r'export\s*\{([^}]*)\}', s):
            for w in re.findall(r'(\w+)', m.group(1)): out.add(w)
        for m in re.finditer(r'module\.exports\s*=\s*(?:async\s+)?function\s+(\w+)', s): out.add(m.group(1))
        for m in re.finditer(r'module\.exports\s*=\s*(\w+)\s*;', s):      # module.exports = X; var X = { 'k': fn, ... }
            lm = re.search(r'(?:var|let|const)\s+%s\s*=\s*\{(.*?)\n\};' % re.escape(m.group(1)), s, re.S)
            if lm:
                for w in re.findall(r"['\"]?\w+['\"]?\s*:\s*(\w+)\s*,?\s*(?://.*)?$", lm.group(1), re.M): out.add(w)
    return out


pub = {}
table = []
for r in rows:
    k = (r['lib'], r['name'])
    rec = latest.get(k)
    if rec is None: v, why, mode = 'UNKNOWN', 'not run', ''
    else:
        v = rec['final'].replace('FALSE-PROOF', 'UNKNOWN'); why = rec.get('why') or rec.get('note') or ''
        mode = rec.get('mode') or ('summaries: ' + ','.join(rec['summ_used']) if rec.get('summ_used') else '')
        if rec.get('bounds'): why = rec['bounds'] if not why else why
    lib = r['lib']
    if lib not in pub: pub[lib] = public_names(lib)
    table.append({'lib': lib, 'name': r['name'], 'public': r['name'] in pub[lib], 'verdict': v, 'why': why, 'mode': mode,
                  'before': old.get(k, {}).get('verdict', 'NEW'), 'secs': (rec or {}).get('secs'), 'tests': (rec or {}).get('tests', {}) and {kk: (rec['tests'] or {}).get(kk) for kk in ('n', 'values', 'diff')}})
json.dump(table, open('data/pv3_table.json', 'w'), indent=1)
from collections import Counter
c = Counter(t['verdict'] for t in table); cp = Counter(t['verdict'] for t in table if t['public'])
cb = Counter(t['before'] for t in table)
lines = ['| lib | function | public | before | now | how / why |', '|---|---|---|---|---|---|']
for t in table: lines.append('| %s | %s | %s | %s | %s | %s |' % (t['lib'], t['name'], 'yes' if t['public'] else '', t['before'], t['verdict'], (t['mode'] + ' ' + t['why'])[:120].replace('|', '/')))
lines.append(''); lines.append('NOW: ' + str(dict(c)) + ' of %d' % len(table)); lines.append('PUBLIC: ' + str(dict(cp)) + ' of %d' % sum(cp.values())); lines.append('BEFORE (pv2): ' + str(dict(cb)))
open('data/pv3_table.md', 'w', encoding='utf-8').write('\n'.join(lines))
print('\n'.join(lines[-3:]))
