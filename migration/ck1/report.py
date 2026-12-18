"""ck1/report.py: join READ meta + realiser results (realise_*.jsonl, pg_*.jsonl, dx_*.jsonl) -> out/table_rb1.json (one row per function of BENCH.md, rebuilt or can't + ONE reason)."""
import json, os, glob, collections
A = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/ck1/out/')
LIBS = [l['name'] for l in json.load(open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/ck1/libs.json')))['libs']]
def rank(x): return 3 if x['status'] == 'exact-checked' and isinstance(x.get('expr'), list) and x['expr'][0] != 'lit' else 2 if x['status'] == 'exact-checked' else 1 if x['status'] in ('refuted', 'lost_after_cex', 'open') else 0
best = {}
for fn in sorted(glob.glob(A + 'mg1/realise_*.jsonl') + glob.glob(A + 'mg1/pg_*.jsonl') + glob.glob(A + 'mg1/dx_*.jsonl')):
    for l in open(fn, encoding='utf8'):
        r = json.loads(l); old = best.get(r['id'])
        if old is None or rank(r) > rank(old): best[r['id']] = r; r['src_file'] = os.path.basename(fn)
rows = []
for L in LIBS:
    meta = json.load(open(A + 'mg1/meta_%s.json' % L))
    for m in meta['fns']:
        nm = m['name']; id_ = 'mg1/%s/%s::%s|f0@0' % (L, m['file'], nm)
        F = m.get('features') or {}
        e = dict(lib=L, file=m['file'], name=nm, public=bool(m.get('public')), calls=m.get('calls', []), deps=[d['module'] for d in m.get('deps', [])], features={k: v for k, v in F.items() if v},
                 read=m['status'] == 'read', types=m.get('types'), goodShare=m.get('goodShare'), nHang=m.get('nHang', 0), nThrow=m.get('nThrow', 0))
        r = best.get(id_)
        if m['status'] in ('no-function', 'read-error'): e.update(status='cant', code='cannot-load', why=m.get('why', m['status']))
        elif m['status'] == 'no-params': e.update(status='cant', code='no-parameters', why='the reader needs parameters to probe; this function has none (it reads other state)')
        elif m['status'] == 'poor-table': e.update(status='cant', code='reader-no-good-rows' if not m.get('nHang') else 'reader-hangs', why=m.get('why', 'poor table'))
        elif r is None: e.update(status='cant', code='not-run', why='realiser did not run on this item')
        elif r['status'] == 'exact-checked' and rank(r) == 3 and ('const' in str(r.get('how')) or r['expr'] == ['absv']): e.update(status='cant', code='constant-only', why='the program is a constant after a guard (%s); a constant is not a rebuild' % r.get('how'))
        elif r['status'] == 'exact-checked' and rank(r) == 3: e.update(status='rebuilt', code='ok', how=r.get('how'), expr=r['expr'], tree=r.get('tree'), src=r.get('src_file'))
        elif r['status'] == 'exact-checked': e.update(status='cant', code='constant-only', why='the table fits only a constant (counts as not rebuilt)')
        elif r['status'] in ('not-in-language', 'nojob'): e.update(status='cant', code='table-outside-language', why=r.get('why', r['status']))
        elif r['status'] == 'error': e.update(status='cant', code='checker-error', why=r.get('why', ''))
        elif r['status'] == 'refuted' and r.get('refuted_by') == 'strong-check':
            e.update(status='cant', code='refuted-by-strong-check', why='a candidate fit the table and the old checks but the STRONG check found an input where it differs from the real function: ' + json.dumps(r.get('first_bad'))[:300], strong=r.get('strong'))
        else:
            fb = r.get('first_bad')
            code = ('loops' if F.get('loops') else 'recursion' if F.get('recursion') else 'map-set' if F.get('mapset') else 'closure/callbacks' if (F.get('closure') or F.get('callbacks')) else 'regex' if F.get('regex') else
                    'string-building/coercion' if (F.get('strbuild') or F.get('coercion')) else 'object-fields/throw' if (F.get('objects') or F.get('throws')) else 'calls a dependency' if m.get('deps') else 'no program found (too big/unknown ops)')
            e.update(status='cant', code=code, why='net + checker found no program (%s)' % r['status'] + ('; a candidate was REFUTED by the real function: ' + json.dumps(fb)[:160] if fb else ''))
        e['realiser'] = r['status'] if r else None
        rows.append(e)
json.dump(rows, open(A + 'table_rb1.json', 'w'), indent=1)
print('functions', len(rows), 'rebuilt (checker)', sum(e['status'] == 'rebuilt' for e in rows))
for L in LIBS:
    a = [e for e in rows if e['lib'] == L]; print('| %s | %d | %d |' % (L, len(a), sum(e['status'] == 'rebuilt' for e in a)))
c = collections.Counter(e['code'] for e in rows if e['status'] == 'cant'); print("can't:"); [print('  ', k, v) for k, v in c.most_common()]
print('rebuilt:', [(e['lib'], e['name'], e['how']) for e in rows if e['status'] == 'rebuilt'])
