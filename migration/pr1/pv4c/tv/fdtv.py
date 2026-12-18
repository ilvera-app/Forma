"""PV4: translation validation, rtlib.rs fdlibm port (t4/ty1/rt/rtlib.rs, mod fdl / fda) vs V8 13.6 src/base/ieee754.cc (the engine inside node 24.14).
usage: python tv/fdtv.py NAME [domain]   NAME in sin cos tan ..."""
import sys, os, re, time, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.dirname(H))
import lowprio
from tvlib import *
RS = open(os.path.join(H, '..', '..', 't4', 'ty1', 'rt', 'rtlib.rs'), encoding='utf-8').read()
CC = open(os.path.join(H, '..', 'ref', 'ieee754_136.cc'), encoding='utf-8').read()
def brace_block(s, start):
    j = s.index('{', start); d = 0
    for k in range(j, len(s)):
        if s[k] == '{': d += 1
        elif s[k] == '}':
            d -= 1
            if d == 0: return s[start:k + 1]
def rust_mod(name):
    i = RS.index('pub mod %s {' % name); b = brace_block(RS, i); return b[b.index('{') + 1:-1]
def c_func(sig):
    i = CC.index(sig); return brace_block(CC, i)
C_FUNCS = {}
def c_source(names):
    out = []
    for nm in names:
        sig = {'__ieee754_rem_pio2': 'int32_t __ieee754_rem_pio2(double x, double *y) {', '__kernel_cos': 'double __kernel_cos(double x, double y) {', '__kernel_sin': 'double __kernel_sin(double x, double y, int iy) {',
               '__kernel_tan': 'double __kernel_tan(double x, double y, int iy) {', 'sin': '#else\ndouble sin(double x) {', 'cos': '#else\ndouble cos(double x) {', 'tan': 'double tan(double x) {',
               'asin': 'double asin(double x) {', 'acos': 'double acos(double x) {', 'atan': 'double atan(double x) {', 'atan2': 'double atan2(double y, double x) {', 'pow': 'double pow(double x, double y) {'}[nm]
        i = CC.index(sig)
        if sig.startswith('#else'): i += 6
        out.append(brace_block(CC, i).replace('V8_INLINE ', ''))
    return '\n'.join(out)
def run(name, c_deps, c_name, r_name, nargs, rust_src, dom_fn, timeout=int(os.environ.get('TV_TO', '300')), argt=None):
    t0 = time.time()
    argt = argt or ['f64'] * nargs
    xs = [Const('x', F64) if a == 'f64' else BitVec('iy', 32) for a in argt] if nargs != 2 else [Const('x', F64), Const('y', F64)]
    print('paths...', flush=True)
    A = Interp('cpp', c_source(c_deps)); B = Interp('rust', rust_src)
    dom = dom_fn(xs, A)
    for it in (A, B):
        it.assume.append(dom); it.solver.add(dom)
    pa = A.run_paths(c_name, [V(a, x) for a, x in zip(argt, xs)]); pb = B.run_paths(r_name, [V(a, x) for a, x in zip(argt, xs)])
    print('pathsA', len(pa), 'pathsB', len(pb), 'feas', A.nfeas, B.nfeas, round(time.time() - t0, 1), flush=True)
    if os.environ.get('TVCHECK'): res0 = concrete_check(name, pa, pb, xs, NODE[name][0], NODE[name][1], N=int(os.environ['TVCHECK']), dom=dom); print('concrete check', res0, flush=True)
    if os.environ.get('TVCHECK') and name in NODE: print('concrete check', concrete_check(name, pa, pb, xs, NODE[name][0], NODE[name][1], N=int(os.environ['TVCHECK']), dom=dom), flush=True)
    res = {'name': name, 'pathsA': len(pa), 'pathsB': len(pb), 'feasA': A.nfeas, 'feasB': B.nfeas, 'pairs': []}
    assume = [dom] + list(BITS_DECLS.values())
    out = []; bad = 0; unk = 0; n = 0
    for ga, va in pa:
        for gb, vb in pb:
            g = And(ga, gb, Not(veq(va, vb)))
            g = simplify(g)
            if is_false(g): continue
            s = Solver(); s.set('timeout', timeout * 1000); s.add(*assume); s.add(g); t1 = time.time(); r = s.check(); n += 1
            print('  pair', n, str(r), round(time.time() - t1, 1), flush=True)
            out.append({'status': str(r)})
            if r == sat:
                bad += 1; m = s.model(); out[-1]['cex'] = {str(x): str(m.eval(x, model_completion=True)) for x in xs}
            elif r != unsat: unk += 1
            else:
                from_dump = os.environ.get('TVDUMP')
                if from_dump:
                    os.makedirs(from_dump, exist_ok=True); s2 = Solver(); s2.add(*assume); s2.add(g); open(os.path.join(from_dump, '%s_%d.smt2' % (name, n)), 'w').write('(set-logic ALL)\n' + s2.to_smt2())
    res.update(goals=n, sat=bad, unknown=unk, status='PROVEN' if (bad == 0 and unk == 0) else ('REFUTED' if bad else 'UNKNOWN'), secs=round(time.time() - t0, 1), detail=out[:8])
    return res

from concheck import concrete_check
def dom_medium(xs, A):
    x = xs[0]; b = bits_var(x); ix = Extract(62, 32, b)      # 31-bit |high word|
    return And(BITS_DECLS[b.decl().name()], Or(ULE(ix, BitVecVal(0x413921fb, 31)), UGE(ix, BitVecVal(0x7ff00000, 31))))
def dom_all(xs, A): return BoolVal(True)
NODE = {'sin': ('Math.sin(a[0])', 'sin'), 'cos': ('Math.cos(a[0])', 'cos'), 'tan': ('Math.tan(a[0])', 'tan'), 'asin': ('Math.asin(a[0])', 'asin'), 'acos': ('Math.acos(a[0])', 'acos'), 'atan': ('Math.atan(a[0])', 'atan'), 'atan2': ('Math.atan2(a[0],a[1])', 'atan2'), 'k_cos': ('0', 'none'), 'k_sin': ('0', 'none')}
NODE = {'sin': ('Math.sin(a[0])', 'sin'), 'cos': ('Math.cos(a[0])', 'cos'), 'tan': ('Math.tan(a[0])', 'tan'), 'asin': ('Math.asin(a[0])', 'asin'), 'acos': ('Math.acos(a[0])', 'acos'), 'atan': ('Math.atan(a[0])', 'atan'), 'atan2': ('Math.atan2(a[0],a[1])', 'atan2')}
JOBS = {
 'k_sin': (['__kernel_sin'], '__kernel_sin', 'k_sin', 3, None),
}
if __name__ == '__main__':
    nm = sys.argv[1]
    fdl = rust_mod('fdl'); fda = rust_mod('fda')
    if nm == 'sin': r = run('sin', ['__kernel_sin', '__kernel_cos', '__ieee754_rem_pio2', 'sin'], 'sin', 'sin', 1, fdl, dom_medium)
    elif nm == 'cos': r = run('cos', ['__kernel_sin', '__kernel_cos', '__ieee754_rem_pio2', 'cos'], 'cos', 'cos', 1, fdl, dom_medium)
    elif nm == 'tan': r = run('tan', ['__kernel_tan', '__ieee754_rem_pio2', 'tan'], 'tan', 'tan', 1, fdl, dom_medium)
    elif nm == 'asin': r = run('asin', ['asin'], 'asin', 'asin', 1, fdl, dom_all)
    elif nm == 'acos': r = run('acos', ['acos'], 'acos', 'acos', 1, fdl, dom_all)
    elif nm == 'atan': r = run('atan', ['atan'], 'atan', 'fd_atan', 1, fda, dom_all)
    elif nm == 'atan2': r = run('atan2', ['atan', 'atan2'], 'atan2', 'fd_atan2', 2, fda, dom_all)
    elif nm == 'ksin': r = run('k_sin', ['__kernel_sin'], '__kernel_sin', 'k_sin', 3, fdl, dom_all, argt=['f64', 'f64', 'i32'])
    elif nm == 'kcos': r = run('k_cos', ['__kernel_cos'], '__kernel_cos', 'k_cos', 2, fdl, dom_all)
    print(json.dumps(r, indent=1))
