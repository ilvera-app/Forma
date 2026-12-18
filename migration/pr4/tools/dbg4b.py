import sys, runpy
sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/pv4')); sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/e2e'))
import inv
_co = inv.check_obligations
def co(deadline):
    d = _co(deadline); print('DROPS', sorted(map(str, d))); 
    for side in 'AB':
        for k, recs in inv.INV.recs[side].items():
            for r in recs:
                print(side, k, 'entry', {n: str(v[0])[:200] for n, v in r['ventry'].items()})
                for pc, vals in r['steps']: print(side, k, 'step', {n: str(v[0])[:300] for n, v in vals.items()}, 'pc', [str(p)[:150] for p in pc[-3:]])
    return d
inv.check_obligations = co
sys.argv = [sys.argv[0]] + sys.argv[1:]
runpy.run_path((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/pr4/tools/dbg4.py'), run_name='__main__')
