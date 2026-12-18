"""PR4 debug only: same as e2e/pv_glue.py one ..., but also prints the full prover record (P2REC line). Not used for verdicts."""
import sys
g = open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/e2e/pv_glue.py'), encoding='utf8').read()
g = g.replace("code = compile(src,", "src = src.replace(\"    print('P2RESULT ' + json.dumps({'verdict'\", \"    print('P2REC ' + json.dumps({k: v for k, v in rec.items() if k != 'witnesses'}, default=str)[:6000]); print('P2RESULT ' + json.dumps({'verdict'\", 1)\ncode = compile(src,", 1)
sys.argv = ['pv_glue.py'] + sys.argv[1:]
exec(compile(g, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/e2e/pv_glue.py'), 'exec'), {'__name__': '__main__', '__file__': (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/e2e/pv_glue.py')})
