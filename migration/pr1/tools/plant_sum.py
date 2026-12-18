import json, glob, collections, os
AI = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/')
tot = collections.Counter()
for f in sorted(glob.glob(AI + 'pr1/pv4c/data/p2out/rust_plant_pr1_*.json')):
    d = json.load(open(f)); nm = os.path.basename(f)[len('rust_plant_pr1_'):-5]
    c = collections.Counter(r['final'] for r in d); tot.update(c)
    print(nm, dict(c), [r['kind'] for r in d if r['final'] in ('PROVEN', 'BOUNDED')])
print('TOTAL', dict(tot))
