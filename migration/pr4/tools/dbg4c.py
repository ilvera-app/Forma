import sys, runpy, time
sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/pv4')); sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/e2e'))
import inv
_co = inv.check_obligations
def co(deadline):
    if not getattr(inv, '_w', False):
        inv._w = True; oc = inv.chk
        def chk(a, g, ms=8000):
            t = time.time(); r = oc(a, g, ms); print('CHK', r, round(time.time() - t, 1), str(g)[:120].replace('\n', ' '), flush=True); return r
        inv.chk = chk
    d = _co(deadline); print('DROPS', sorted(map(str, d)), flush=True); return d
inv.check_obligations = co
runpy.run_path((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/pr4/tools/dbg4.py'), run_name='__main__')
