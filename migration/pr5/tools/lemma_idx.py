"""PR5 A16 lemmas (z3, all inputs): the Rust-side index models of pv4/rust2.py equal the JS-side ones of pv4/sem.py for every
f64 index x and every text length n < 2^32. If all are unsat (= equal), pv_pr5 A16 may use one shared term for both sides."""
import sys, os, time
sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/pv4')); os.chdir((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/pv4'))
from z3 import *
import sem, rust2
x = FP('x', Float64()); y = FP('y', Float64()); s = Const('s', SeqSort(BitVecSort(16))); n = Length(s)
pre = [n < 2 ** 32]
L = {
 'slice_from (rel_idx)': sem.rel_idx_i(x, n) != rust2.r_rel_idx(x, n),
 'substring (clamp_idx)': sem.clamp_idx_i(x, n) != rust2.r_clamp_idx(x, n),
 'charAt': sem.s_char_at(s, x) != rust2.r_s_char_at(s, x),
 'charCodeAt': Not(fpEQ(sem.s_code_at(s, x), rust2.r_s_code_at(s, x)) if False else sem.s_code_at(s, x) == rust2.r_s_code_at(s, x)),
 'slice(a,b)': sem.s_slice(s, x, y) != rust2.r_s_slice(s, x, y),
 'slice(a)': sem.s_slice(s, x, None) != rust2.r_s_slice(s, x, None),
 'substring(a,b)': sem.s_substring(s, x, y) != rust2.r_s_substring(s, x, y),
}
for k, g in L.items():
    t0 = time.time(); so = Solver(); so.set('timeout', 600000); so.add(*pre); so.add(g); r = so.check()
    print(k, r, round(time.time() - t0, 1), flush=True)
# must-fail controls (expected sat)
C = {'control rel vs clamp': sem.rel_idx_i(x, n) != rust2.r_clamp_idx(x, n), 'control slice(a) vs slice(a+1)': sem.s_slice(s, x, None) != rust2.r_s_slice(s, fpAdd(RNE(), x, FPVal(1.0, Float64())), None)}
for k, g in C.items():
    so = Solver(); so.set('timeout', 60000); so.add(*pre); so.add(g); print(k, so.check(), flush=True)
print('same term rel_idx:', eq(simplify(sem.rel_idx_i(x, n)), simplify(rust2.r_rel_idx(x, n))))
