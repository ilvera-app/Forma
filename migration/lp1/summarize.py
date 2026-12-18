"""SUMMARY.md: one table over all libraries from e2e/out/<lib>/summary.json"""
import json, glob, os
E2E = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/lp1/')
rows = [json.load(open(p)) for p in sorted(glob.glob(E2E + 'out/*/summary.json'))]
o = ['# E2E SUMMARY: one command, 20 frozen libraries', '',
     'Columns: functions found / exact (translator replays clean) / typed (typed Rust replays clean) / proven (PROVEN level) / gate pass (all rules G1-G7) / bugs found (real, in the ORIGINAL; false alarms and design choices not counted).', '',
     '| library | functions | exact | typed | proven | gate pass | bugs found | refuted | not migrated | crate builds | crate tests |', '|---|---|---|---|---|---|---|---|---|---|---|']
T = dict(functions=0, exact=0, typed=0, proven=0, gate_pass=0, bugs_real=0, refuted=0, not_migrated=0, dec=0)
for r in rows:
    t = r['tests']
    o.append(f"| {r['lib']} | {r['functions']} | {r['exact']} | {r['typed']} | {r['proven']} | {r['gate_pass']} | {r['bugs_real']} | {r['refuted']} | {r['not_migrated']} | {r['crate_builds']} | {('%d ok %d fail' % (t['passed'], t['failed'])) if t else '-'} |")
    for k in ('functions', 'exact', 'typed', 'proven', 'gate_pass', 'bugs_real', 'refuted', 'not_migrated'):
        T[k] += r[k]
    T['dec'] += r['decisions']
o.append(f"| TOTAL | {T['functions']} | {T['exact']} | {T['typed']} | {T['proven']} | {T['gate_pass']} | {T['bugs_real']} | {T['refuted']} | {T['not_migrated']} | | |")
o += ['', f"Policy decisions logged (training rows): {T['dec']}"]
open(E2E + 'SUMMARY.md', 'w').write('\n'.join(o) + '\n')
print('\n'.join(o))
# rebuild the global training file from the per-library logs (exactly one row per decision)
n = 0
with open(E2E + 'training/decisions.jsonl', 'w', encoding='utf8') as out:
    for p in sorted(glob.glob(E2E + 'out/*/decisions.jsonl')):
        for ln in open(p, encoding='utf8'):
            out.write(ln); n += 1
print('training rows:', n)
