"""PR5 debug driver: e2e/pv_glue.py, plus every UNKNOWN end goal written (simplified) to pr5/tmp/unk_<i>.txt. Not used for verdicts."""
import sys, os
sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/pv4')); sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/e2e'))
os.chdir((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/pv4'))
import p2eq, types
from z3 import simplify, And
N = [0]
real = p2eq.dual
def dump(kind, asserts):
    if kind == 'unk' and N[0] < 6:
        open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/pr5/tmp/unk_%d.txt') % N[0], 'w', encoding='utf8').write(str(simplify(And(*asserts)))[:200000]); N[0] += 1
    return real.dump(kind, asserts)
p2eq.dual = types.SimpleNamespace(dump=dump, on=real.on)
g = open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/e2e/pv_glue.py'), encoding='utf8').read()
sys.argv = ['pv_glue.py'] + sys.argv[1:]
exec(compile(g, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/e2e/pv_glue.py'), 'exec'), {'__name__': '__main__', '__file__': (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/e2e/pv_glue.py')})
