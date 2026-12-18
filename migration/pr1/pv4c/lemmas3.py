"""PV3 lemmas: printed-Rust index helpers == JS-spec index helpers (sem.py), proven by z3 over pure FP/BV64 (no Int, no Seq), for ALL doubles and every string length nb < 2^32.
usage: python lemmas3.py -> data/lemmas3.json"""
import lowprio, json, time, os
from sem import *
import rust2
from rust2 import rb_code_at, rb_rel_idx, rb_clamp_idx, r_js_round
x = Const('x', F64); nb = BitVec('nb', 64)
L = {}
def lem(n):
    def d(f): L[n] = f; return f
    return d
@lem('clamp_idx')
def _(): return rb_clamp_idx(x, nb) != clamp_bv(x, nb)
@lem('rel_idx')
def _(): return rb_rel_idx(x, nb) != rel_bv(x, nb)
@lem('code_at')
def _():
    # s only enters through its length: ok flag and index agree
    big, fin, neg = fin_bv(x)
    ok1 = And(Not(big), fin >= 0, fin < nb)
    ii = rust2.r_to_int_or_inf(x); l = fpToFP(RNE_, nb, F64)
    bad = Or(fpLT(ii, ZERO), fpGEQ(ii, l)); idx = fpToSBV(RTZ_, If(bad, ZERO, ii), BV64)
    return Or(ok1 != Not(bad), And(ok1, fin != idx))
@lem('js_round')
def _(): return Not(nsame(r_js_round(x), js_round(x)))   # sem.js_round is the FP form of the spec (see its docstring)
if __name__ == '__main__':
    import sys
    res = json.load(open('data/lemmas3.json')) if os.path.exists('data/lemmas3.json') else {}
    for n, f in L.items():
        if sys.argv[1:] and n not in sys.argv[1:]: continue
        s = Solver(); s.set('timeout', 300000); s.add(ULT(nb, BitVecVal(2 ** 32, 64))); s.add(f())
        t = time.time(); r = s.check()
        res[n] = {'status': 'proven' if r == unsat else ('REFUTED' if r == sat else 'unknown'), 'secs': round(time.time() - t, 1)}
        print(n, res[n], flush=True)
    json.dump(res, open('data/lemmas3.json', 'w'), indent=1)
