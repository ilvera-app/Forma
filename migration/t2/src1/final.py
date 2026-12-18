"""src1/final.py: THE SCORE of SRC1 on the frozen list (181). Reads out/check_<lib>.json (concept check vs real JS), out/print_<lib>.json (printer),
out/cargo_build.log (rustc -D warnings), out/rust_results.txt (Rust vs real JS), out/clippy.log (clippy -D warnings). Writes out/score.json and out/table.md."""
import json, glob, re, os, collections
A = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/src1/out/')
libs = [l['name'] for l in json.load(open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/rb1/libs.json')))['libs']]
build = open(A + 'cargo_build.log', encoding='utf8', errors='ignore').read()
failed_build = set(re.findall(r"could not compile `(lib_\w+)`", build))
clippy = open(A + 'clippy.log', encoding='utf8', errors='ignore').read() if os.path.exists(A + 'clippy.log') else ''
clippy_done = 'CLIPPYDONE' in clippy
clippy_bad = set(re.findall(r"could not compile `(lib_\w+)`", clippy))
rust = {}
if os.path.exists(A + 'rust_results.txt'):
    for l in open(A + 'rust_results.txt', encoding='utf8', errors='ignore'):
        p = l.rstrip('\n').split('\t')
        if p[0] == 'RESULT' and len(p) >= 5: rust[(p[1], p[2])] = (int(p[3]), int(p[4]), p[5] if len(p) > 5 else '')
rows = []
for lib in libs:
    chk = json.load(open(A + f'check_{lib}.json')); pr = json.load(open(A + f'print_{lib}.json')); crate = pr['crate']
    for r in chk:
        key = r['file'] + '::' + r['name']; p = pr['fns'].get(key, {})
        row = dict(lib=lib, file=r['file'], name=r['name'], public=bool(r['exported']), nconcepts=r.get('nconcepts'))
        if not r['lifted']: row.update(status="can't", why='lift: ' + str(r['why'])); rows.append(row); continue
        if r.get('check') != 'ok': row.update(status="can't", why='concept check: ' + str(r.get('check')) + ' ' + json.dumps(r.get('first'))[:200]); rows.append(row); continue
        row['concept_ok'] = True; row['inputs'] = r['n']; row['hang_left_out'] = r['hang']; row['slow_left_out'] = r.get('limit', 0)
        if not p.get('printed'):
            why = p.get('why') or 'not printed'
            code = 'dependency package' if 'dependency' in why else ('printer' )
            row.update(status="can't", why=code + ': ' + why[:200]); rows.append(row); continue
        row['printed'] = True
        if crate in failed_build: row.update(status="can't", why='rust compile (rustc -D warnings)'); rows.append(row); continue
        rr = rust.get((lib, key))
        if not rr or rr[0] == 0: row.update(status="can't", why='rust: no cases / not run'); rows.append(row); continue
        row['rust_cases'] = rr[0]
        if rr[1] > 0: row.update(status="can't", why='rust mismatch %d of %d: %s' % (rr[1], rr[0], rr[2][:160])); rows.append(row); continue
        row['rust_ok'] = True
        row['clippy_clean'] = clippy_done and crate not in clippy_bad
        row.update(status='rebuilt_pending_clippy' if not row['clippy_clean'] else 'rebuilt'); rows.append(row)
tot = len(rows)
c = collections.Counter(r['status'] for r in rows)
rebuilt_nc = [r for r in rows if r['status'] in ('rebuilt', 'rebuilt_pending_clippy')]
summary = dict(total=tot, rebuilt_all_four=c['rebuilt'], rust_equal_but_clippy_not_clean=c['rebuilt_pending_clippy'], cant=c["can't"],
               lifted=sum(1 for r in rows if not (r.get('why', '') or '').startswith('lift')), concept_ok=sum(1 for r in rows if r.get('concept_ok')),
               printed=sum(1 for r in rows if r.get('printed')), rust_equal=sum(1 for r in rows if r.get('rust_ok')),
               public_total=sum(1 for r in rows if r['public']), public_rust_equal=sum(1 for r in rows if r['public'] and r.get('rust_ok')),
               clippy_done=clippy_done, clippy_failed_crates=sorted(clippy_bad), failed_build=sorted(failed_build))
json.dump(dict(summary=summary, rows=rows), open(A + 'score.json', 'w'), indent=1)
print(json.dumps(summary, indent=1))
per = collections.defaultdict(lambda: collections.Counter())
for r in rows:
    per[r['lib']]['n'] += 1
    if r.get('concept_ok'): per[r['lib']]['concept'] += 1
    if r.get('printed'): per[r['lib']]['printed'] += 1
    if r.get('rust_ok'): per[r['lib']]['rust'] += 1
    if r['status'] == 'rebuilt': per[r['lib']]['rebuilt'] += 1
print('| library | functions | concept-check equal | printed | Rust equal to JS | rebuilt (all four incl. clippy) |\n|---|---|---|---|---|---|')
for lib in libs: p = per[lib]; print(f"| {lib} | {p['n']} | {p['concept']} | {p['printed']} | {p['rust']} | {p['rebuilt']} |")
why = collections.Counter()
for r in rows:
    if r['status'] == "can't": why[re.split(r'[:(]', r['why'])[0].strip() + ((': ' + r['why'].split(':', 1)[1].strip()[:50]) if r['why'].startswith(('printer', 'dependency', 'lift')) else '')] += 1
print('\ncan\'t reasons:'); [print(' ', n, k) for k, n in why.most_common()]
