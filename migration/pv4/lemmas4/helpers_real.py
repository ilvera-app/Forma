"""PV4: the numeric / index helpers of the REAL runtime source (t4/ty1/rt/rtlib.rs, text unchanged) proven against
  (1) an exact integer-arithmetic spec (no roundToIntegral, no to_int_or_inf: bits of x, shifts, 1160-bit signed integers), and
  (2) the spec terms the proof engine uses (sem.clamp_bv / sem.rel_bv / sem.js_round),
for ALL doubles and every length < 2^32. The Rust text is run by the same symbolic interpreter that validated the fdlibm port (tv/tvlib.py).
This replaces the PV3 hand transcriptions (rust2.rb_*) by the real source.  Each lemma: z3 + cvc5 (+ certificate for the ones that are small).
usage: python lemmas4/helpers_real.py [names]"""
import sys, os, re, time, json, subprocess
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(H)
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'tv'))
import lowprio
from z3 import *
import sem
from tvlib import Interp, V, veq, vite, to_t, F64
RS = open(os.path.join(ROOT, '..', 't4', 'ty1', 'rt', 'rtlib.rs'), encoding='utf-8').read()
CVC5 = os.path.join(ROOT, 'tools', 'cvc5dl', 'cvc5-Win64-x86_64-static', 'bin', 'cvc5.exe'); OUT = os.path.join(ROOT, 'data4')
def fn_text(name):
    i = RS.index('pub fn %s(' % name); j = RS.index('{', i); d = 0
    for k in range(j, len(RS)):
        if RS[k] == '{': d += 1
        elif RS[k] == '}':
            d -= 1
            if d == 0: return RS[i:k + 1]
W = 1160
bits = BitVec('xbits', 64)
x = fpBVToFP(bits, F64)
nb = BitVec('nb', 64)
fin = And(Not(fpIsNaN(x)), Not(fpIsInf(x)))
expf = Extract(62, 52, bits); frac = Extract(51, 0, bits); sgn = Extract(63, 63, bits) == BitVecVal(1, 1)
M = If(expf == 0, ZeroExt(W - 52, frac), ZeroExt(W - 53, Concat(BitVecVal(1, 1), frac)))
kk = If(expf == 0, BitVecVal(1074, W), BitVecVal(1075, W) - ZeroExt(W - 11, expf))     # value = X / 2^kk  (kk <= 0: integral)
X = If(sgn, -M, M)
integral = And(expf != 0, ULE(BitVecVal(1075, 11), expf))
shl = ZeroExt(W - 11, expf) - BitVecVal(1075, W)
T = If(integral, X << shl, If(sgn, -((-X) >> kk), X >> kk))       # exact truncation toward zero, signed 1160-bit integer
N = ZeroExt(W - 64, nb)
def lo64(v): return Extract(63, 0, v)
spec_clamp = If(fpIsNaN(x), BitVecVal(0, 64), If(fpIsInf(x), If(fpIsNegative(x), BitVecVal(0, 64), nb), lo64(If(T < 0, BitVecVal(0, W), If(T > N, N, T)))))
spec_rel = If(fpIsNaN(x), BitVecVal(0, 64), If(fpIsInf(x), If(fpIsNegative(x), BitVecVal(0, 64), nb),
              lo64(If(T < 0, If(N + T < 0, BitVecVal(0, W), N + T), If(T > N, N, T)))))
spec_toint = If(fpIsNaN(x), fpPlusZero(F64), If(fpIsInf(x), x, If(T == 0, fpPlusZero(F64), fpToFP(RNE(), Extract(63, 0, T) if False else T, F64))))
def exact_round_f():
    two = BitVecVal(2, W)
    R = (two * X + (BitVecVal(1, W) << kk)) >> (kk + BitVecVal(1, W))
    d = If(R == 0, If(sgn, fpMinusZero(F64), fpPlusZero(F64)), fpToFP(RNE(), R, F64))
    return If(Or(fpIsNaN(x), fpIsInf(x)), x, If(integral, x, d))
def run_fn(name, args):
    it = Interp('rust', fn_text('to_int_or_inf') + chr(10) + (fn_text(name) if name != 'to_int_or_inf' else '')); paths = it.run_paths(name, args)
    out = paths[-1][1]
    for g, v in reversed(paths[:-1]): out = vite(g, v, out)
    return out, it
def lem_clamp():
    o, it = run_fn('clamp_idx', [V('f64', x), V('u64', nb)])
    return And(ULT(nb, BitVecVal(2 ** 32, 64)), Not(o.e == spec_clamp))
def lem_rel():
    o, it = run_fn('rel_idx', [V('f64', x), V('u64', nb)])
    return And(ULT(nb, BitVecVal(2 ** 32, 64)), Not(o.e == spec_rel))
def lem_toint():
    o, it = run_fn('to_int_or_inf', [V('f64', x)])
    return Not(veq(o, V('f64', spec_toint)))
def lem_clamp_sem():
    o, it = run_fn('clamp_idx', [V('f64', x), V('u64', nb)])
    return And(ULT(nb, BitVecVal(2 ** 32, 64)), Not(o.e == sem.clamp_bv(x, nb)))
def lem_rel_sem():
    o, it = run_fn('rel_idx', [V('f64', x), V('u64', nb)])
    return And(ULT(nb, BitVecVal(2 ** 32, 64)), Not(o.e == sem.rel_bv(x, nb)))
def lem_round_exact():
    o, it = run_fn('js_round', [V('f64', x)])
    return Not(veq(o, V('f64', exact_round_f())))
def lem_round_sem():
    o, it = run_fn('js_round', [V('f64', x)])
    return Not(veq(o, V('f64', sem.js_round(x))))
L = {'real_clamp_idx_exact': lem_clamp, 'real_rel_idx_exact': lem_rel, 'real_to_int_or_inf_exact': lem_toint, 'real_clamp_idx_eq_sem': lem_clamp_sem, 'real_rel_idx_eq_sem': lem_rel_sem,
     'real_js_round_exact': lem_round_exact, 'real_js_round_eq_sem': lem_round_sem}
if __name__ == '__main__':
    res = {}
    names = sys.argv[1:] or list(L)
    for n in names:
        g = L[n](); r = {}
        s = Solver(); s.set('timeout', 900000); s.add(g); t = time.time(); r['z3'] = str(s.check()); r['z3_secs'] = round(time.time() - t, 1)
        p = os.path.join(OUT, 'lemmaR_%s.smt2' % n); s2 = Solver(); s2.add(g); open(p, 'w').write('(set-logic ALL)\n' + s2.to_smt2())
        t = time.time()
        try: r['cvc5'] = subprocess.run([CVC5, '--tlimit=900000', p], capture_output=True, text=True, timeout=1000).stdout.split()[0]
        except Exception as e: r['cvc5'] = 'error'
        r['cvc5_secs'] = round(time.time() - t, 1)
        r['verdict'] = 'PROVEN-2' if (r['z3'] == 'unsat' and r['cvc5'] == 'unsat') else ('REFUTED' if 'sat' in (r['z3'], r['cvc5']) and 'unsat' not in (r['z3'],) and r['z3'] == 'sat' else 'UNKNOWN')
        if r['z3'] == 'sat': r['cex'] = str(s.model())[:300]
        res[n] = r; print(n, r, flush=True)
        json.dump(res, open(os.path.join(OUT, 'lemmasR.json'), 'w'), indent=1)
