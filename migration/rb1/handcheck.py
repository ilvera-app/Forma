"""rb1/handcheck.py: print (up to 20) rebuilt functions: real JS source next to the rebuilt program, for reading by hand."""
import json, sys
A = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/rb1/out/')
T = json.load(open(A + 'table_final.json')); src = {}
import glob
for f in glob.glob(A + 'src/*.json'): src.update(json.load(open(f, encoding='utf8')))
reb = [e for e in T if e['final'] in ('rebuilt', 'checker-only')]
for e in reb[:int(sys.argv[1]) if len(sys.argv) > 1 else 20]:
    print('=' * 70); print(e['lib'], e['name'], 'types', json.dumps(e['types'])[:200]); print('JS:', src.get(e['lib'] + '|' + e['file'] + '|' + e['name'], '?')[:600].replace('\r', '')); print('PROGRAM:', json.dumps(e['expr'])[:500], 'how', e.get('how'))
