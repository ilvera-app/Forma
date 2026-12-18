"""PR3: PROVEN count from the e2e graphs now, and which functions are new vs run13 (pr3/census_run13.md)."""
import json, glob
base = set()
for l in open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/pr3/census_run13.md'), encoding='utf8'):
    if l.startswith('| ') and not l.startswith('| stage'):
        p = [x.strip() for x in l.strip('|\n').split('|')]
        if len(p) >= 4: base.add(p[2] + '/' + p[3])
prov = []; lost = []
for f in sorted(glob.glob((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/e2e/out/*/graph.json'))):
    g = json.load(open(f, encoding='utf8'))
    for k, n in g.items():
        if n.get('kind') != 'fn': continue
        key = n['lib'] + '/' + n['name']
        if n.get('level') == 'PROVEN': prov.append(key)
print('PROVEN now:', len(prov))
print('new vs run13:', sorted(k for k in prov if k in base))
