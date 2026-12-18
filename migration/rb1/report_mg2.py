"""mg2/report_mg2.py: join READ meta + realiser results -> out/table_mg2.json and a printed before/after table (before = MG1 table).
usage: python report_mg2.py"""
import json, os, glob, collections
A = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/mg2/out/')
LIBS6 = ['string-similarity', 'fill-range', 'dequal', 'js-levenshtein', 'ini', 'parse-numeric-range']; EXTRA = ['escape-html', 'fast-json-stable-stringify', 'rfdc']
def rank(x): return 3 if x['status'] == 'exact-checked' and isinstance(x.get('expr'), list) and x['expr'][0] != 'lit' else 2 if x['status'] == 'exact-checked' else 1 if x['status'] in ('refuted', 'lost_after_cex', 'open') else 0
best = {}
for fn in sorted(glob.glob(A + 'mg2/realise_*.jsonl')):
    for l in open(fn, encoding='utf8'):
        r = json.loads(l); old = best.get(r['id'])
        if old is None or rank(r) > rank(old): best[r['id']] = r
before = {(e['lib'], e['name'], e['file']): e for e in json.load(open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/mg1/out/table_mg1.json')))}
rows = []
for L in LIBS6 + EXTRA:
    p = A + 'mg2/meta_%s.json' % L
    if not os.path.exists(p): continue
    meta = json.load(open(p))
    for m in meta['fns']:
        nm = m['name']; id_ = 'mg1/%s/%s::%s|f0@0' % (L, m['file'], nm)
        e = dict(lib=L, file=m['file'], name=nm, public=m.get('public'), calls=m.get('calls', []), deps=[d['module'] for d in m.get('deps', [])], features={k: v for k, v in (m.get('features') or {}).items() if v},
                 read=m['status'] == 'read', types=m.get('types'), goodShare=m.get('goodShare'), nHang=m.get('nHang', 0))
        r = best.get(id_); F = m.get('features') or {}
        b = before.get((L, nm, m['file']))
        e['before'] = b['status'] if b else None
        if m['status'] in ('refused-dep',): e.update(status='cant', code='dependency', why=m['why'])
        elif r is None and m['status'] == 'read': e.update(status='cant', code='not-run', why='realiser did not run on this item')
        elif r is None: e.update(status='cant', code='no-table', why=m.get('why') or m['status'])
        elif r['status'] == 'exact-checked' and rank(r) == 3: e.update(status='rebuilt', code='ok', how=r.get('how'), expr=r['expr'], tree=r.get('tree'))
        elif r['status'] == 'exact-checked': e.update(status='cant', code='constant-only', why='the table fits only a constant (counts as not rebuilt)')
        elif r['status'] in ('not-in-language', 'nojob'): e.update(status='cant', code='table-outside-language', why=r.get('why', r['status']))
        elif r['status'] == 'error': e.update(status='cant', code='checker-error', why=r.get('why', ''))
        else:
            fb = r.get('first_bad')
            code = ('loops' if F.get('loops') else 'recursion' if F.get('recursion') else 'map-set' if F.get('mapset') else 'closure/callbacks' if (F.get('closure') or F.get('callbacks')) else 'regex' if F.get('regex') else
                    'string-building/coercion' if (F.get('strbuild') or F.get('coercion')) else 'calls a dependency' if m.get('deps') else 'no program found')
            e.update(status='cant', code=code, why='net + checker found no program (%s)' % r['status'] + ('; a candidate was REFUTED by the real function: ' + json.dumps(fb)[:200] if fb else ''))
        e['realiser'] = r['status'] if r else None; e['n_objfield'] = r.get('n_objfield') if r else None
        rows.append(e)
json.dump(rows, open(A + 'table_mg2.json', 'w'), indent=1)
print('| library | functions | MG1 rebuilt | MG2 rebuilt |')
tot = collections.Counter()
for L in LIBS6 + EXTRA:
    a = [e for e in rows if e['lib'] == L]
    if not a: continue
    rb = sum(1 for e in a if e['before'] == 'rebuilt'); ra = sum(e['status'] == 'rebuilt' for e in a)
    print('| %s | %d | %s | %d |' % (L, len(a), rb if L in LIBS6 else 'n/a', ra))
    if L in LIBS6: tot['n'] += len(a); tot['b'] += rb; tot['a'] += ra
    else: tot['nx'] += len(a); tot['ax'] += ra
print('| ALL 6 | %d | %d | %d |' % (tot['n'], tot['b'], tot['a'])); print('| 3 extra | %d | n/a | %d |' % (tot['nx'], tot['ax']))
c = collections.Counter(e['code'] for e in rows if e['status'] == 'cant'); print("can't reasons:"); [print('  ', k, v) for k, v in c.most_common()]
print('rebuilt:', [(e['lib'], e['name'], e['how']) for e in rows if e['status'] == 'rebuilt'])
