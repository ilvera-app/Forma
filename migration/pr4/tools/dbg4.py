"""PR4 debug driver: e2e/pv_glue.py + the PR4 glue lines applied in memory (pv_pr4 install, prep_js, inv for Vec params) + P2REC print.
Used to test pv_pr4 before it is hooked into the official glue. Not used for verdicts."""
import sys, os
sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/e2e'))
g = open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/e2e/pv_glue.py'), encoding='utf8').read()
NL = chr(10)
EXTRA = [("    f = D['funcs'][idx]" + NL, "    f = __import__('pv_pr4').prep_js(D['funcs'][idx], row['types'])" + NL),
         ("and os.environ.get('NOINV') != '1' and primonly:", "and os.environ.get('NOINV') != '1' and (primonly or __import__('pv_pr4').ACTIVE[0]):"),
         ("    print('P2RESULT ' + json.dumps({'verdict'", "    print('P2REC ' + json.dumps({k: v for k, v in rec.items() if k != 'witnesses'}, default=str)[:6000]); print('P2RESULT ' + json.dumps({'verdict'")]
if 'pv_pr4' not in g:
    g = g.replace("        pv_t4helpers.install()" + NL, "        pv_t4helpers.install()" + NL + "        import pv_pr4; pv_pr4.install()" + NL, 1)
    g = g.replace("for a, b in SUBS:", "SUBS += EXTRA_PR4" + NL + "for a, b in SUBS:", 1)
else:
    g = g.replace("for a, b in SUBS:", "SUBS += EXTRA_PR4[2:]" + NL + "for a, b in SUBS:", 1)
sys.argv = ['pv_glue.py'] + sys.argv[1:]
exec(compile(g, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/e2e/pv_glue.py'), 'exec'), {'__name__': '__main__', '__file__': (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/e2e/pv_glue.py'), 'EXTRA_PR4': EXTRA})
