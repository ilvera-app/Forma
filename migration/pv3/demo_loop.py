"""PV2 demo: the loop-invariant engine (inv.py) on small hand-made pairs (NOT part of the 61).  JS side = LW1 term written by hand, Rust side = printed-style text."""
import lowprio, sys, json, os, time
from sem import *
import engine, inv
from engine import run_function, Unsupported
from rust3 import rust3_run, parse3
from p2eq import check_equiv2

def fn(params, body): return {'name': 'f', 'params': [{'pat': ['pvar', p], 'def': None, 'rest': False} for p in params], 'body': body, 'arrow': False, 'exprBody': False, 'strict': False, 'selfBind': False}
def V(x): return ['var', x]
def N(x): return ['num', x]
def sumloop(extra):
    return fn(['n'], [['var', ['pvar', 'i'], N(0)], ['var', ['pvar', 's'], N(0)],
        ['while', ['bin', 'lt', V('i'), V('n')], ['block', [['expr', ['assign', '=', V('s'), ['bin', 'add', V('s'), ['bin', 'add', V('i'), N(extra)]]]], ['expr', ['update', '++', False, V('i')]]]]],
        ['return', V('s')]])
RS = """use rtlib::*;
pub fn f(n: f64) -> f64 {
    let mut i: f64 = 0.0_f64;
    let mut s: f64 = 0.0_f64;
    'l0: while i < n {
    {
    s = s + (i + %s);
    i += 1.0;
    }
    }
    s
}

#[allow(dead_code)] #[derive(Debug, Clone)] enum J { Null, B(bool), N(f64), S(String), A(Vec<J>), O(Vec<(String, J)>) }
"""
for name, ja, rb in (('sum 0..n-1 (same)', 0, '0.0_f64'), ('sum with planted bug (+1 in Rust)', 0, '1.0_f64')):
    f = sumloop(ja); text = RS % rb
    params = [JV.num(Const('p0', F64))]
    P = parse3(text)
    t0 = time.time()
    try:
        RA, RB, asm, summ = inv.prove_loops(lambda: run_function([], f, params, bound=4), lambda: rust3_run(text, params, bound=4, parsed=P)[0], f['body'], P[0][P[2]]['body'], time.time() + 60)
        eq = check_equiv2(RA, RB, params, assume=asm, ms1=3000, ms2=10000, total_s=30)
        print(name, '->', eq.get('status'), 'domain', eq.get('domain'), 'cuts', eq.get('active_cuts'), 'invariant', json.dumps(summ), round(time.time() - t0, 1))
    except Unsupported as e:
        print(name, '-> UNSUPPORTED', e, round(time.time() - t0, 1))
