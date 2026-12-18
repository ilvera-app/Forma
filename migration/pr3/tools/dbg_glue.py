"""PR3 debug: run e2e/pv_glue.py but dump each equality goal (SMT2) and its z3 result/time. Not used for verdicts.
usage: python dbg_glue.py OUTDIR <pv_glue args...>"""
import sys, os, time, runpy
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
sys.argv = [sys.argv[0]] + sys.argv[2:]
sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/pv4'))
import p2eq
from z3 import Solver, unknown
orig = p2eq.check_equiv2
def wrapped(RA, RB, params, **kw):
    G = p2eq.goals(RA, RB)
    ca, cb = p2eq.cut_conds(RA), p2eq.cut_conds(RB)
    from z3 import Not
    notcut = [Not(c) for c, _ in ca + cb] + list(kw.get('assume', ()))
    with open(out + '/goals.txt', 'w', encoding='utf8') as f:
        f.write('paths A=%d B=%d goals=%d\n' % (len(RA['paths']), len(RB['paths']), len(G)))
        for i, (g, lab) in enumerate(G):
            s = Solver(); s.add(*notcut); s.add(g)
            open(out + '/g%d.smt2' % i, 'w', encoding='utf8').write(s.to_smt2())
            f.write('goal %d %s size=%d\n' % (i, lab, len(s.to_smt2())))
    t = time.time(); r = orig(RA, RB, params, **kw); r['dbg_secs'] = time.time() - t
    open(out + '/eq.txt', 'w').write(repr({k: v for k, v in r.items() if k != 'witnesses'}))
    return r
p2eq.check_equiv2 = wrapped
import atexit
import inv as _inv
_pl = _inv.prove_loops
def pl(*a, **k):
    t = time.time()
    try:
        r = _pl(*a, **k); print('DBG inv ok %.1fs' % (time.time() - t), r[3], flush=True); return r
    except BaseException as e:
        print('DBG inv FAIL %.1fs %r' % (time.time() - t, e), flush=True); raise
_inv.prove_loops = pl
sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/e2e')); import pv_abs
atexit.register(lambda: print('DBG abs', pv_abs.STATS, flush=True))
runpy.run_path((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/e2e/pv_glue.py'), run_name='__main__')
