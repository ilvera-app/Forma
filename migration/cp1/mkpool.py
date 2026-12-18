"""cp1/mkpool.py: dump ck1 aimed material (strings, numbers) per library file -> out/pool.json (uses ck1/lib/modlits.py read-only)"""
import sys, json
sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/ck1/lib'))
import modlits
libs = json.load(open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/rb1/libs.json')))['libs']
out = {}
def num(x):
    if x != x: return {'$n': 'NaN'}
    if x in (float('inf'), float('-inf')): return {'$n': 'Infinity' if x > 0 else '-Infinity'}
    if x == 0 and str(x).startswith('-'): return {'$n': '-0'}
    return x
for l in libs:
    for f in l['files']:
        strs, nums, info = modlits.harvest(l['name'], f)
        out[l['name'] + '/' + f] = {'strs': [s.encode('utf-16', 'surrogatepass').decode('utf-16', 'replace') if False else s for s in strs][:1500], 'nums': [num(x) for x in nums][:600]}
        print(l['name'], f, len(strs), len(nums))
json.dump(out, open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/cp1/out/pool.json'), 'w'), ensure_ascii=True)
