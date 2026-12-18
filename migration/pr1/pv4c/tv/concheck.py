"""PV4: concrete check of the translation-validation interpreter itself. The symbolic C++ result (A) and the symbolic Rust result (B), evaluated at N concrete doubles,
must equal real node (Math.*) and the real compiled rtlib (strtest/h.exe). Guards against an interpreter bug that would make both sides 'equal' for a wrong reason."""
import os, sys, random, struct, subprocess
H = os.path.dirname(os.path.abspath(__file__))
from z3 import *
from tvlib import F64, BITS_DECLS, BITS_EXPR

NODE_JS = r'''
const b=new DataView(new ArrayBuffer(8));
const f=(h)=>{b.setBigUint64(0,BigInt("0x"+h));return b.getFloat64(0)};
const o=(x)=>{if(x!==x)return "n:7ff8000000000000";b.setFloat64(0,x);return "n:"+b.getBigUint64(0).toString(16).padStart(16,"0")};
const L=require("fs").readFileSync(0,"utf8").split("\n").filter(Boolean);
for(const l of L){const a=l.split("\t").slice(1).map(s=>f(s.slice(2)));console.log(o(EXPR));}
'''

def hexb(v):
    return 'n:7ff8000000000000' if v != v else 'n:%016x' % struct.unpack('<Q', struct.pack('<d', v))[0]

def same(p, q):
    if p == q: return True
    if p is None or q is None: return False
    return p[:6] == 'n:7ff8' and q[:6] == 'n:7ff8' and (int(p[2:], 16) & (2 ** 52 - 1)) != 0 and (int(q[2:], 16) & (2 ** 52 - 1)) != 0

def concrete_check(name, pa, pb, xs, node_expr, rust_op, N=200, dom=None, seed=1):
    r = random.Random(seed); vals = []
    specials = [0.0, -0.0, 0.5, -0.5, 1.0, -1.0, 0.7853981633974483, 1.5707963267948966, 3.141592653589793, 1e-10, 1e-300, 100.0, 12345.678, 1e5, 1e6, float('nan'), float('inf'),
                float('-inf'), 2.0, 0.1, 0.9999999999999999, 0.975, 0.9751, 0.3, 0.28125, 0.78125, 1.0000000000000002, 5e-324, 2.0 ** -28, 2.0 ** -27]
    while len(vals) < N:
        c = r.random()
        if c < 0.25: v = r.choice(specials)
        elif c < 0.6: v = r.uniform(-4, 4)
        elif c < 0.85: v = r.uniform(-1.6e6, 1.6e6)
        else: v = struct.unpack('<d', struct.pack('<Q', r.getrandbits(64)))[0]
        vals.append(v)
    nx = len(xs)
    cases = [[v] + [r.choice(specials) for _ in range(nx - 1)] for v in vals]
    lines = ['%s\t%s' % (rust_op, '\t'.join(hexb(a) for a in c)) for c in cases]
    inp = '\n'.join(lines) + '\n'
    exe = subprocess.run([os.path.join(H, '..', 'strtest', 'h.exe')], input=inp, capture_output=True, text=True).stdout.split('\n')
    nd = subprocess.run(['node', '-e', NODE_JS.replace('EXPR', node_expr)], input=inp, capture_output=True, text=True).stdout.split('\n')
    out = {'n': 0, 'A_node': 0, 'B_exe': 0, 'exe_node': 0, 'skip': 0, 'ex': []}
    assume = ([dom] if dom is not None else []) + list(BITS_DECLS.values())
    for c, e, nv in zip(cases, exe, nd):
        subs = [(x, (fpNaN(F64) if v != v else FPVal(v, F64))) for x, v in zip(xs, c)]
        # bit patterns of every double whose bits the programs looked at, in creation order (each depends only on earlier ones)
        ok = True
        for nm, (b, xe) in BITS_EXPR.items():
            val = simplify(substitute(xe, *subs))
            if not is_fp_value(val): ok = False; break
            bits = 0x7ff8000000000000 if val.isNaN() else simplify(fpToIEEEBV(val)).as_long()
            subs.append((b, BitVecVal(bits, 64)))
        if not ok: out['skip'] += 1; continue
        def res(paths):
            hit = [v for g, v in paths if is_true(simplify(substitute(g, *subs)))]
            if len(hit) != 1: return None
            x = simplify(substitute(hit[0].e, *subs))
            if is_fp_value(x): return 'n:7ff8000000000000' if x.isNaN() else 'n:%016x' % simplify(fpToIEEEBV(x)).as_long()
            return None
        a, b = res(pa), res(pb)
        out['n'] += 1
        out['A_node'] += same(a, nv); out['B_exe'] += same(b, e); out['exe_node'] += same(e, nv)
        if not (same(a, nv) and same(b, e) and same(e, nv)) and len(out['ex']) < 3: out['ex'].append({'x': hexb(c[0]), 'A': a, 'node': nv, 'B': b, 'exe': e})
    return out
