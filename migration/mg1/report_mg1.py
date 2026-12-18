"""mg1/report_mg1.py: join READ meta + realiser results (+ project-graph results) -> out/table_<mode>.json and a printed before/after table.
usage: python report_mg1.py   (needs out/mg1/realise_*.jsonl, out/ft1like/realise_*.jsonl, optional out/mg1/pg_*.jsonl, out/rust/rust_<lib>.json)"""
import json, os, glob, collections, sys
A = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/mg1/out/')
LIBS = ['string-similarity', 'fill-range', 'dequal', 'js-levenshtein', 'ini', 'parse-numeric-range']; FT1 = LIBS[:3]
def rank(x): return 3 if x['status'] == 'exact-checked' and isinstance(x.get('expr'), list) and x['expr'][0] != 'lit' else 2 if x['status'] == 'exact-checked' else 1 if x['status'] in ('refuted', 'lost_after_cex', 'open') else 0
def load_best(mode, pat):
    best = {}
    for fn in sorted(glob.glob(A + mode + '/' + pat)):
        for l in open(fn, encoding='utf8'):
            r = json.loads(l); old = best.get(r['id'])
            if old is None or rank(r) > rank(old): best[r['id']] = r
    return best
DEMOTED = {('fill-range', 'stringify'): 'DEMOTED by hand test: stringify(1, 2, {stringify: true}) is true in JS but the program gives false. The exact check passed it (7506 inputs) because its aimed inputs carry no object with the key `stringify`: the checker is too weak for object fields'}
def build(mode):
    best = load_best(mode, 'realise_*.jsonl'); pg = load_best(mode, 'pg_*.jsonl') if mode == 'mg1' else {}
    for i, r in pg.items():
        if i not in best or rank(r) > rank(best[i]): r['via_pg'] = True; best[i] = r
    rows = []
    for L in LIBS:
        meta = json.load(open(A + '%s/meta_%s.json' % (mode, L)))
        for m in meta['fns']:
            nm = m['name']; id_ = 'mg1/%s/%s::%s|f0@0' % (L, m['file'], nm)
            e = dict(lib=L, file=m['file'], name=nm, public=m.get('public'), calls=m.get('calls', []), deps=[d['module'] for d in m.get('deps', [])], features={k: v for k, v in (m.get('features') or {}).items() if v},
                     read=m['status'] == 'read', types=m.get('types'), goodShare=m.get('goodShare'), nHang=m.get('nHang', 0))
            r = best.get(id_)
            F = m.get('features') or {}
            if m['status'] in ('refused-dep',): e.update(status='cant', code='dependency', why=m['why'])
            elif r is None and m['status'] == 'read': e.update(status='cant', code='not-run (stopped for time)', why='realiser run was stopped before this item (counted as NOT rebuilt)')
            elif r is None: e.update(status='cant', code='no-table', why=m.get('why') or m['status'])
            elif r['status'] == 'exact-checked' and rank(r) == 3: e.update(status='rebuilt', code='ok', how=r.get('how'), expr=r['expr'], uses_call=r.get('uses_call', False), via_pg=r.get('via_pg', False))
            elif r['status'] == 'exact-checked': e.update(status='cant', code='constant-only', why='the table fits only a constant (counts as not rebuilt)')
            elif r['status'] in ('not-in-language', 'nojob'): e.update(status='cant', code='table-outside-language', why=r.get('why', r['status']))
            elif r['status'] == 'error': e.update(status='cant', code='checker-error', why=r.get('why', ''))
            else:
                code = ('loops' if F.get('loops') else 'recursion' if F.get('recursion') else 'map-set' if F.get('mapset') else 'closure/callbacks' if (F.get('closure') or F.get('callbacks')) else 'regex' if F.get('regex') else
                        'string-building/coercion' if (F.get('strbuild') or F.get('coercion')) else 'calls a dependency' if m.get('deps') else 'no program found (no loop / recursion / Map in the source)')
                e.update(status='cant', code=code, why='net + checker found no program (%s)' % r['status'])
            if mode == 'mg1' and (L, nm) in DEMOTED and e['status'] == 'rebuilt': e.update(status='cant', code='checker-weak (demoted)', why=DEMOTED[(L, nm)])
            e['realiser'] = r['status'] if r else None
            rows.append(e)
    json.dump(rows, open(A + 'table_%s.json' % mode, 'w'), indent=1)
    return rows
T = {m: build(m) for m in ('mg1', 'ft1like')}
ft1 = json.load(open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/ft1/out/table.json')))
out = []
print('| library | functions | FT1 rebuilt | ft1like rebuilt (ablation) | MG1 rebuilt | MG1 READ usable | MG1 call-using |')
tot = collections.Counter()
for L in LIBS:
    a = [e for e in T['mg1'] if e['lib'] == L]; b = [e for e in T['ft1like'] if e['lib'] == L]; f = [e for e in ft1 if e['lib'] == L]
    ra, rb = sum(e['status'] == 'rebuilt' for e in a), sum(e['status'] == 'rebuilt' for e in b); rf = sum(e['status'] == 'rebuilt' for e in f) if f else None
    print('| %s | %d | %s | %d | %d | %d | %d |' % (L, len(a), ('%d/%d' % (rf, len(f))) if f else 'not run', rb, ra, sum(e['read'] for e in a), sum(1 for e in a if e.get('uses_call'))))
    tot['n'] += len(a); tot['mg1'] += ra; tot['fl'] += rb
    if L in FT1: tot['n3'] += len(a); tot['mg13'] += ra; tot['fl3'] += rb; tot['ft13'] += rf
print('| ALL 6 | %d | - | %d | %d | | |' % (tot['n'], tot['fl'], tot['mg1']))
print('| FT1 3 libs | %d | %d | %d | %d | | |' % (tot['n3'], tot['ft13'], tot['fl3'], tot['mg13']))
print()
c = collections.Counter(e['code'] for e in T['mg1'] if e['status'] == 'cant'); print('MG1 can\'t reasons (ranked):'); [print('  ', k, v) for k, v in c.most_common()]
c2 = collections.Counter(e['code'] for e in T['ft1like'] if e['status'] == 'cant'); print('ft1like can\'t reasons:'); [print('  ', k, v) for k, v in c2.most_common()]
print('rebuilt MG1:', [(e['lib'], e['name']) for e in T['mg1'] if e['status'] == 'rebuilt'])
print('rebuilt ft1like:', [(e['lib'], e['name']) for e in T['ft1like'] if e['status'] == 'rebuilt'])
