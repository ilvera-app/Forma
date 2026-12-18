"""PR4 demo: loop invariant + a loop that writes a different value into an old array (same length).
A: function(n){ var a=[0]; for (var i=0; i<n; i++) a[0]=i;   return a[0]; }
B: function(n){ var a=[0]; for (var i=0; i<n; i++) a[0]=i+1; return a[0]; }      (n=1: A gives 0, B gives 1 -> NOT equal)
usage: python loop_heap.py   (env PR4_OFF=1 = old pv4 behaviour)"""
import sys, os, time
sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/pv4')); sys.path.insert(1, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/e2e'))
sys.setrecursionlimit(100000)
os.chdir((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/pv4'))
import pv_t4helpers; pv_t4helpers.install()
import engine, inv, p2eq
from sem import *
from engine import run_function, Unsupported
def fn(rhs):
    body = [['var', ['pvar', 'a'], ['arr', [['num', 0]]]],
            ['for', ['var', ['pvar', 'i'], ['num', 0]], ['bin', 'lt', ['var', 'i'], ['var', 'n']], ['update', '++', False, ['var', 'i']],
             ['block', [['expr', ['assign', '=', ['get', ['var', 'a'], ['num', 0], False], rhs]]]]],
            ['return', ['get', ['var', 'a'], ['num', 0], False]]]
    return {'name': 'f', 'params': [{'pat': ['pvar', 'n'], 'def': None, 'rest': False}], 'body': body, 'arrow': False, 'exprBody': False, 'strict': False, 'selfBind': False}
FA = fn(['var', 'i']); FB = fn(['bin', 'add', ['var', 'i'], ['num', 1]])
n = Const('p0', F64)
mk = lambda F: (lambda: run_function([], F, [JV.num(n)], bound=4))
try:
    RA, RB, asm, summ = inv.prove_loops(mk(FA), mk(FB), FA['body'], FB['body'], time.time() + 300)
    r = p2eq.check_equiv2(RA, RB, [n], assume=asm)
    print('PR4_OFF' if os.environ.get('PR4_OFF') == '1' else 'PR4_ON', 'loop invariant accepted', summ, '-> end check:', r.get('status'), r.get('domain'), r.get('active_cuts'))
except Unsupported as e:
    print('PR4_OFF' if os.environ.get('PR4_OFF') == '1' else 'PR4_ON', 'refused:', e)
