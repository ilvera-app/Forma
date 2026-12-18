"""PV4: Math.round/floor/ceil/trunc in EXACT form, no reals: the spec is exact integer arithmetic on the bits of x.
x = (-1)^s * M * 2^-k (k = 1075 - exponent field, 1074 for subnormals). floor = X >>a k, ceil = -((-X) >>a k), trunc = toward zero, round = floor(x+1/2) = (2X + 2^k) >>a (k+1).
When k <= 0 x is an integer (all results = x). A zero result takes the sign of x (ES 21.3.2.x: floor/ceil/trunc/round of -0 and of values in (-1,0) cut to zero give -0).
Each query goes to z3 AND (as smt2 file) to cvc5. usage: python lemmas4/round_exact.py [names]"""
import sys, os, time, subprocess, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(H))
import lowprio
from z3 import *
import sem
from sem import F64, RNE_, RTZ_, RTP_, RTN_, js_round, nsame
from rust2 import r_js_round
OUT = os.path.join(H, '..', 'data4'); os.makedirs(OUT, exist_ok=True)
CVC5 = os.path.join(H, '..', 'tools', 'cvc5dl', 'cvc5-Win64-x86_64-static', 'bin', 'cvc5.exe')
W = 1160
bits = BitVec('xbits', 64)
x = fpBVToFP(bits, F64)   # every bit pattern; NaN patterns are guarded by `fin` / handled by round_nonfinite
fin = And(Not(fpIsNaN(x)), Not(fpIsInf(x)))
expf = Extract(62, 52, bits); frac = Extract(51, 0, bits); s = Extract(63, 63, bits) == BitVecVal(1, 1)
M = If(expf == 0, ZeroExt(W - 52, frac), ZeroExt(W - 53, Concat(BitVecVal(1, 1), frac)))
kk = If(expf == 0, BitVecVal(1074, W), BitVecVal(1075, W) - ZeroExt(W - 11, expf))
integral = And(expf != 0, ULE(BitVecVal(1075, 11), expf))        # k <= 0
X = If(s, -M, M)
one = BitVecVal(1, W)
def asr(v, n): return v >> n   # z3 >> on BitVec is arithmetic
def to_fp(R, zero_neg):
    r64 = Extract(63, 0, R)
    d = fpToFP(RNE_, r64, F64)
    return If(R == 0, If(zero_neg, fpNeg(fpZero(F64, True)) if False else fpMinusZero(F64), fpPlusZero(F64)), d)
def ex_floor(): return asr(X, kk)
def ex_ceil(): return -asr(-X, kk)
def ex_trunc(): return If(s, ex_ceil(), ex_floor())
def ex_round(): return asr(2 * X + (one << kk), kk + 1)
def spec(which): 
    R = {'floor': ex_floor, 'ceil': ex_ceil, 'trunc': ex_trunc, 'round': ex_round}[which]()
    return If(integral, x, to_fp(R, s))
def bad(impl, which): return And(fin, Not(nsame(impl, spec(which))))
L = {
 'floor_sem':  (lambda: bad(fpRoundToIntegral(RTN_, x), 'floor'), 'Math.floor as used by sem/engine = fp.roundToIntegral RTN  == exact integer floor, all finite doubles'),
 'ceil_sem':   (lambda: bad(fpRoundToIntegral(RTP_, x), 'ceil'), 'Math.ceil = fp.roundToIntegral RTP == exact'),
 'trunc_sem':  (lambda: bad(fpRoundToIntegral(RTZ_, x), 'trunc'), 'Math.trunc = fp.roundToIntegral RTZ == exact'),
 'round_sem':  (lambda: bad(js_round(x), 'round'), 'sem.js_round (FP form) == floor(x+1/2) exact'),
 'round_rust': (lambda: bad(r_js_round(x), 'round'), 'rtlib js_round (rust2 transcription) == floor(x+1/2) exact'),
 'round_nonfinite': (lambda: And(Not(fin), Not(nsame(js_round(x), x)), Not(nsame(r_js_round(x), x))) , 'NaN, +-inf unchanged'),
}
def run(name, f, desc):
    g = f(); res = {'desc': desc}
    sv = Solver(); sv.set('timeout', 900000); sv.add(g)
    t = time.time(); rz = sv.check(); res['z3'] = str(rz); res['z3_secs'] = round(time.time() - t, 1)
    p = os.path.join(OUT, 'lemma_%s.smt2' % name)
    s2 = Solver(); s2.add(g); open(p, 'w').write('(set-logic ALL)\n' + s2.to_smt2())
    t = time.time()
    try: c = subprocess.run([CVC5, '--tlimit=900000', p], capture_output=True, text=True, timeout=1000).stdout.strip().split()[0]
    except Exception as e: c = 'error:' + repr(e)[:40]
    res['cvc5'] = c; res['cvc5_secs'] = round(time.time() - t, 1)
    res['verdict'] = 'PROVEN' if (res['z3'] == 'unsat' and c == 'unsat') else ('REFUTED' if res['z3'] == 'sat' or c == 'sat' else 'UNKNOWN')
    if res['z3'] == 'sat': res['cex'] = str(sv.model())
    return res
if __name__ == '__main__':
    out = {}
    for n, (f, d) in L.items():
        if sys.argv[1:] and n not in sys.argv[1:]: continue
        out[n] = run(n, f, d); print(n, out[n], flush=True)
    json.dump(out, open(os.path.join(OUT, 'lemmas4_round.json'), 'w'), indent=1)
