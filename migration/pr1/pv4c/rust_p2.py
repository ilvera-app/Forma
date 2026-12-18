"""P2: printed TYPED Rust (ty1/out/rust/*.rs) == lifted original (LW1 term)?  usage: python rust_p2.py orig|plant [bound] [only_name] [nplant]
orig : the printed Rust as it is.   plant: planted bugs put into the Rust text (control: every real difference must be REFUTED with an input run in the real Rust exe vs real node).
Verdicts: PROVEN (unbounded, inputs = the printed types) / BOUNDED (loops <= bound, stated) / REFUTED (input re-run: compiled Rust exe vs real node differ) / UNKNOWN."""
import lowprio, sys, json, os, re, random, subprocess, time, struct, traceback, hashlib
from sem import *
import engine
from engine import run_function, Unsupported
from equiv import base_consts
from p2eq import check_equiv2
from rust3 import rust3_run, parse3

mode = sys.argv[1]; bound = int(sys.argv[2]) if len(sys.argv) > 2 else 4
only = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != '-' else None
nplant = int(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4].isdigit() else 4
if mode == 'one': only = None
D = json.load(open('data/terms.json', encoding='utf-8'))
RES = json.load(open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/t3/ty1/out/results.json'), encoding='utf-8'))
RDIR = 'rust'; T3DIR = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/t3/ty1/out/rust'); RTDIR = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/t3/ty1/out/rtlib')
os.makedirs('data/p2out', exist_ok=True); os.makedirs('data/rustbin2', exist_ok=True)
NUMS = [0.0, -0.0, 1.0, 2.0, 3.0, -1.0, 0.5, -0.5, 2.5, 10.0, 100.0, 180.0, 181.0, -181.0, 360.0, 365.0, 1e10, -1e10, 55295.0, 55296.0, 56319.0, 56320.0, 57343.0, 57344.0,
        65535.0, 4.0, 5.0, 9.0, 32.0, 34.0, 48.0, 57.0, 58.0, 92.0, 127.0, 255.0, 256.0, float('nan'), float('inf'), float('-inf'), 90.0, 91.0, -91.0, 1e300, 5e-324, 0.1, 6.283185307179586, 3.141592653589793, 9.5, 1e21]
STRS = ['', 'a', 'b', '12', '0', '9', 'x0', '1a', '\ud800', '\udc00', 'a\ud800', '\U00010000', 'abc', 'abd', 'ab', 'cab', ' ', '*', 'x', 'X', 'abcabc', 'ca', 'bca', 'hello',
        'text/plain', 'a/b', '"', 'a"b', '\\', 'a\\b', '\\"', '1.2.3', ';', 'a;b', ' \t', 'a ', 'a\t', '\t ', '-12', '1e3', 'p', 'P', 'Infinity']


def rnd_num(r):
    if r.random() < 0.55: return r.choice(NUMS)
    if r.random() < 0.5: return r.uniform(-400, 400)
    return struct.unpack('<d', struct.pack('<Q', r.getrandbits(64)))[0]


def rnd_str(r):
    if r.random() < 0.6: return r.choice(STRS)
    return ''.join(r.choice('abcxyz\U00010000\U0010ffff0123 "\\;/\t') for _ in range(r.randint(0, 6)))


def units(s):
    b = s.encode('utf-16-le', 'surrogatepass')
    return [b[i] | (b[i + 1] << 8) for i in range(0, len(b), 2)]


def hexf(x): return '7ff8000000000000' if x != x else '%016x' % struct.unpack('<Q', struct.pack('<d', x))[0]


def gen(t, r):
    if t == 'num': return rnd_num(r)
    if t == 'str': return rnd_str(r)
    if t == 'bool': return r.random() < .5
    if t == 'Option<num>': return None if r.random() < .3 else rnd_num(r)
    raise Unsupported('type ' + t)


def to_enc(t, v):      # node side
    if v is None: return ['u']
    if t in ('num', 'Option<num>'): return ['d', hexf(v)]
    if t == 'bool': return ['b', bool(v)]
    return ['s', units(v)]


def to_json(t, v):     # exe side (ty1 main reads a JSON array)
    if v is None: return 'null'
    if t in ('num', 'Option<num>'): return '"NaN"' if v != v else '"%016x"' % struct.unpack('<Q', struct.pack('<d', v))[0]
    if t == 'bool': return 'true' if v else 'false'
    return '[' + ','.join(str(u) for u in units(v)) + ']'


def exe_dec(line, ret):
    if line.startswith('H') or line == '': return ['hang']
    if line.startswith('E'): return ['throw', line.split(' ')[1] if ' ' in line else 'x']
    v = line[2:]
    if ret == 'num': v = v.strip('"'); return ['d', '7ff8000000000000' if v == 'NaN' else v]
    if ret == 'bool': return ['b', v == 'true']
    if v == 'null': return ['u']
    inner = v[1:-1]
    return ['s', [int(x) for x in inner.split(',')] if inner else []]


def same(a, b):
    if a[0] == 'throw' or b[0] == 'throw': return a[0] == b[0] and (a[1] == b[1] or 'x' in (a[1], b[1]))
    if a[0] != b[0]: return False
    if a[0] == 'd':
        na = a[1][:3] in ('7ff', 'fff') and (int(a[1], 16) & (2 ** 52 - 1)) != 0; nb = b[1][:3] in ('7ff', 'fff') and (int(b[1], 16) & (2 ** 52 - 1)) != 0
        if na and nb: return True
    return a[1:] == b[1:]


def run_exe(exe, lines):
    try:
        p = subprocess.run([exe], input='\n'.join(lines) + '\n', capture_output=True, text=True, timeout=20)
        o = p.stdout.split('\n')
        if len(o) - 1 >= len(lines): return o[:len(lines)]
    except subprocess.TimeoutExpired:
        pass
    out = []; nh = 0
    for ln in lines:
        if nh >= int(os.environ.get('MAX_HANG', '100000')): out.append('H'); continue      # plant runs: a looping mutant is only probed a few times
        try: out.append(subprocess.run([exe], input=ln + chr(10), capture_output=True, text=True, timeout=3).stdout.split(chr(10))[0])
        except subprocess.TimeoutExpired: out.append('H'); nh += 1
    return out


def real_eval(idx, cases, tag):
    jp = 'data/p2out/rjobs_%s_%d.json' % (tag, idx)
    json.dump([{'i': idx, 'cases': cases}], open(jp, 'w'))
    subprocess.run(['node', 'real_eval.mjs', jp, jp + '.out'], capture_output=True, timeout=300)
    return json.load(open(jp + '.out'))[0]['res']


def mutate(text, rnd):
    """plant a bug in the user part of the printed Rust. returns (newtext, rule) or None"""
    a = text.index('use rtlib::*;') + 14; b = text.index('#[allow(dead_code)] #[derive(Debug, Clone)] enum J')
    reg = text[a:b]
    rules = [('plus-minus', r' \+ ', ' - '), ('minus-plus', r' - ', ' + '), ('lt-le', r' < ', ' <= '), ('gt-ge', r' > ', ' >= '), ('and-or', r' && ', ' || '), ('or-and', r' \|\| ', ' && '),
             ('eq-ne', r' == ', ' != '), ('ne-eq', r' != ', ' == '), ('mul-div', r' \* ', ' / '), ('num+1', r'(\d+)(\.0_f64)', None), ('not-drop', r'!\(', '('), ('true-false', r'\btrue\b', 'false'),
             ('ret-zero', r'return (\d+\.0_f64);', None),
             # PV4 rules
             ('sin-cos', r'\bjs_sin\(', 'js_cos('), ('cos-sin', r'\bjs_cos\(', 'js_sin('), ('tan-sin', r'\bjs_tan\(', 'js_sin('), ('asin-acos', r'\bjs_asin\(', 'js_acos('),
             ('float-lit', r'(?<![\w.])(\d+\.\d+)_f64', lambda m: '%s_f64' % repr(float(m.group(1)) + 0.5)), ('str-lit', r's_lit\("([^"]+)"\)', lambda m: 's_lit("%sx")' % m.group(1)),
             ('u16-lit', r'(\d+)u16', lambda m: '%du16' % (int(m.group(1)) + 1)), ('min-max', r'\bjs_min\(', 'js_max('), ('is-nan', r'\.is_nan\(\)', '.is_finite()'),
             ('and-first', r'\bunwrap_or\(', 'unwrap_or(1.0_f64 + ')]
    rnd.shuffle(rules)
    for name, pat, rep in rules:
        ms = list(re.finditer(pat, reg))
        if not ms: continue
        m = rnd.choice(ms)
        if callable(rep): new = rep(m)
        elif rep is None:
            if name == 'num+1': new = str(int(m.group(1)) + 1) + m.group(2)
            else: new = 'return %s.0_f64;' % (int(re.match(r'\d+', m.group(1)).group()) + 1)
        else: new = rep
        reg2 = reg[:m.start()] + new + reg[m.end():]
        return text[:a] + reg2 + text[b:], name
    return None


def ptypes_ok(types):
    return all(t in ('str', 'num', 'bool', 'Option<num>') for t in types)


def rust3_run_body(text):
    fns, consts, first = parse3(text)
    return fns[first]['body']


def tables_for(f):
    """module-level typed-array tables of the function's module: run the REAL module in node (tables.mjs) and take the final content"""
    out = {}
    for st in D['progs'][f['abs']]:
        if st[0] == 'const' and st[1][0] == 'pvar' and st[2] and st[2][0] == 'new' and st[2][1][0] == 'var' and st[2][1][1] in ('Uint8Array', 'Int8Array', 'Uint16Array', 'Int32Array', 'Float64Array'):
            r = subprocess.run(['node', 'tables.mjs', f['abs'], st[1][1]], capture_output=True, text=True, timeout=60)
            if r.returncode == 0: out[st[1][1]] = json.loads(r.stdout)
    return out


SUMM_PATH = 'data/summaries.json'


def fn_closure_hash(fns, name):
    """PV4: hash of the Rust function `name` and of every function of the same file that it (transitively) calls. A callee summary is valid only for exactly this text."""
    import hashlib
    seen = []; todo = [name]
    while todo:
        n = todo.pop()
        if n in seen or n not in fns: continue
        seen.append(n); r = repr(fns[n])
        for m in fns:
            if m not in seen and re.search(r"'%s'" % re.escape(m), r): todo.append(m)
    return hashlib.sha256(''.join(n + repr(fns[n]) for n in sorted(seen)).encode()).hexdigest()[:20]


def snake_name(n):
    r = re.sub(r'[^\w]', '_', n); r = re.sub(r'([a-z0-9])([A-Z])', lambda m: m.group(1) + '_' + m.group(2), r).lower()
    return ('_' + r) if r[:1].isdigit() else r


def load_summaries(lib):
    try: d = json.load(open(SUMM_PATH))
    except Exception: return {}
    def tup(x):
        return tuple(tup(y) for y in x) if isinstance(x, list) else x
    return {n: dict(s, shape=tup(s['shape'])) for n, s in d.get(lib, {}).items()}


def save_summary(lib, name, spec):
    try: d = json.load(open(SUMM_PATH))
    except Exception: d = {}
    d.setdefault(lib, {})[name] = spec
    json.dump(d, open(SUMM_PATH, 'w'))


def prove_one(row, idx, text, exe, rec, nrand=300):
    import types3 as T, dual
    if mode == 'orig' and os.environ.get('DUAL') == '1': dual.start('%s__%s' % (row['lib'], re.sub(r'\W', '_', row['name'])))
    types = row['types']; ret = row['retType']
    r = random.Random(idx * 7 + len(text) % 1000)
    f = D['funcs'][idx]
    tt = [T.parse_type(x) for x in types]; rt = T.parse_type(ret)
    if not all(T.supported(x) for x in tt) or (not T.ret_supported(rt) and ret != 'void'): raise Unsupported('type %s -> %s' % (types, ret))
    plist, has_vec = T.plans(tt)
    primonly = all(isinstance(x, str) or (x[0] == 'opt' and x[1] in ('num', 'str', 'bool')) for x in tt)
    engine.TABLES.clear(); engine.TABLES.update(tables_for(f))
    PARSED = parse3(text)
    engine.SUMM_JS.clear(); engine.SUMM_RS.clear(); del engine.SUMM_USED[:]
    if os.environ.get('SUMM') == '1':
        sm = load_summaries(row['lib'])
        for jsn, spec in sm.items():
            if jsn != row['name'] and spec['rust'] in PARSED[0] and spec['rust'] != PARSED[2]:
                if spec.get('hash') != fn_closure_hash(PARSED[0], spec['rust']): continue      # PV4: the callee text in THIS file must be the text that was proven
                engine.SUMM_JS[jsn] = spec; engine.SUMM_RS[spec['rust']] = spec
    RA = {'paths': [], 'cuts': [], 'steps': 0}; RB = {'paths': [], 'cuts': [], 'steps': 0}
    assume = []; consts = []; inv_notes = []; inv_ok = True; used_inv = False
    for pl in plist:
        lits = T.case_lits(pl)
        engine.DEADLINE[0] = time.time() + float(os.environ.get('RUN_SECS', '120'))
        mkA = lambda pl=pl: run_function(D['progs'][f['abs']], f['fn'], None, bound=bound, build=lambda st: pl.build(st, False))
        mkB = lambda pl=pl: rust3_run(text, None, bound=bound, parsed=PARSED, build=lambda st: pl.build(st, True))[0]
        ra = mkA(); asmA = list(pl.assume); leavesA = list(pl.leaves)
        engine.DEADLINE[0] = time.time() + float(os.environ.get('RUN_SECS', '120'))
        rb = mkB()
        asm_pl = list(asmA)
        if any(c[1] == 'loop-bound' for c in ra['cuts'] + rb['cuts']) and os.environ.get('NOINV') != '1' and primonly:
            # UNBOUNDED loops: relational invariant (inv.py). Only an upgrade: used for this case when every obligation is proven by z3
            try:
                import inv
                engine.DEADLINE[0] = time.time() + float(os.environ.get('INV_SECS', '180'))
                ra2, rb2, asm2, summ = inv.prove_loops(mkA, mkB, f['fn']['body'], PARSED[0][PARSED[2]]['body'], time.time() + float(os.environ.get('INV_SECS', '180')), base=list(pl.assume))
                ra, rb = ra2, rb2; asm_pl += list(asm2); inv_notes.append(summ); used_inv = True
            except Unsupported as e: inv_ok = False; rec['inv_fail'] = str(e)[:120]
            except Exception as e: inv_ok = False; rec['inv_fail'] = 'error: ' + repr(e)[:120]
        for R, src in ((RA, ra), (RB, rb)):
            R['paths'] += [(p + lits, k, s) for p, k, s in src['paths']]
            R['cuts'] += [(p + lits, w) for p, w in src['cuts']]
        assume += [Implies(And(*lits), a) if lits else a for a in asm_pl]
        for c, _ in leavesA:
            if not any(c.eq(x) for x in consts): consts.append(c)
    for n in sorted({n for pl in plist for n in pl.cases}):
        c = Bool('has_' + n)
        if not any(c.eq(x) for x in consts): consts.append(c)
    rec['paths'] = (len(RA['paths']), len(RB['paths'])); rec['plans'] = len(plist)
    eq = {'status': 'skipped', 'domain': 'mc-only', 'active_cuts': []} if os.environ.get('MC_ONLY') == '1' else check_equiv2(RA, RB, consts, assume=assume, ms1=int(os.environ.get('EQ_MS1', '2500')), ms2=int(os.environ.get('EQ_MS2', '9000')), total_s=int(os.environ.get('EQ_TOTAL', '90')), consts=consts)
    if has_vec and eq.get('status') == 'equal' and eq.get('domain') == 'all':
        eq['domain'] = 'bounded-vec'; eq['vec_max'] = T.VEC_MAX
    if used_inv:
        rec['inv'] = {'status': eq.get('status'), 'loops': inv_notes, 'cuts': eq.get('active_cuts')}
        if eq.get('status') == 'equal' and eq.get('domain') == 'all' and not eq.get('active_cuts'):
            eq['mode'] = 'loop-invariant'; eq['loops'] = inv_notes
    rec.update(eq)
    # inputs: tests (compiled Rust exe vs real node on the same inputs)
    cases = [[T.gen(x, r) for x in tt] for _ in range(nrand)]
    lines = ['[' + ','.join(T.to_json(x, v) for x, v in zip(tt, c)) + ']' for c in cases]
    outl = run_exe(exe, lines)
    real = real_eval(idx, [[T.to_enc(x, v) for x, v in zip(tt, c)] for c in cases], 't')
    ntest = bad = nvals = 0; ex = None
    for c, ln, rr in zip(cases, outl, real):
        try: e = T.exe_dec(ln, rt if ret != 'void' else 'void')
        except Exception as exn: e = ['bad', repr(exn)[:60]]
        if rr[0] == 'hang' or e[0] == 'hang': continue
        ntest += 1
        if e[0] != 'throw': nvals += 1
        if not T.same(e, rr):
            bad += 1; ex = ex or {'args': [T.to_enc(x, v) for x, v in zip(tt, c)], 'node': rr, 'rust': e}
    rec['tests'] = {'n': ntest, 'values': nvals, 'diff': bad, 'ex': ex}
    if os.environ.get('MODELCHECK') == '1' and primonly:
        try: rec['modelcheck'] = model_check(RA, RB, consts, tt, rt, cases, outl, real, T)
        except Exception as exn: rec['modelcheck'] = {'error': repr(exn)[:120]}
    st = rec.get('status')
    conf = []
    if st == 'diff' and primonly:
        names = [c.decl().name() for c in consts]
        for w in rec.get('witnesses', []):
            try:
                args = []
                for i, x in enumerate(tt):
                    if isinstance(x, str): args.append(w[names.index('p%d' % i)])
                    else:
                        has = w[names.index('has_p%d' % i)][1]
                        args.append(w[names.index('p%d_v' % i)] if has else ['u'])
                js = '[' + ','.join('null' if a[0] == 'u' else ('true' if a[1] else 'false') if a[0] == 'b' else '"%s"' % a[1] if a[0] == 'd' else '[' + ','.join(map(str, a[1])) + ']' for a in args) + ']'
                e = T.exe_dec(run_exe(exe, [js])[0], rt)
                rr = real_eval(idx, [args], 'w')[0]
                conf.append({'args': args, 'rust': e, 'node': rr, 'differ': (not T.same(e, rr)) and e[0] != 'hang' and rr[0] != 'hang'})
            except Exception as exn:
                conf.append({'args': None, 'differ': False, 'error': repr(exn)[:80]})
        rec['confirm'] = conf
    rec['summ_used'] = list(engine.SUMM_USED)
    unb = (rec.get('domain') == 'all' and not rec.get('active_cuts'))
    bnd = (rec.get('domain') == 'bounded-vec' and not rec.get('active_cuts'))
    witness_ok = any(c['differ'] for c in conf)
    if st == 'diff':
        rec['final'] = 'REFUTED' if (witness_ok or bad) else 'UNKNOWN'
        rec['counterexample'] = next((c for c in conf if c['differ']), rec['tests']['ex'] if bad else None)
    elif st == 'equal':
        if bad: rec['final'] = 'FALSE-PROOF' if unb else 'REFUTED'; rec['counterexample'] = ex
        else: rec['final'] = 'PROVEN' if unb else 'BOUNDED'
        if bnd and not bad: rec['bounds'] = 'Vec parameters of length <= %d' % T.VEC_MAX
    else:
        rec['final'] = 'REFUTED' if bad else 'UNKNOWN'      # a real differing input (compiled Rust vs real node) refutes even when the solver timed out
        if bad: rec['counterexample'] = ex
    if rec['final'] == 'PROVEN' and all(isinstance(x, str) and x in ('num', 'str', 'bool') for x in tt) and all(k == 'ret' for _, k, _ in RA['paths'] + RB['paths']):
        shapes = [engine.shape_of(s) for _, _, s in RA['paths']]
        if shapes and all(s is not None and s == shapes[0] for s in shapes):
            save_summary(row['lib'], row['name'], {'rust': PARSED[2], 'args': list(tt), 'shape': shapes[0], 'uf': 'sum_%s_%s' % (row['lib'], PARSED[2]), 'hash': fn_closure_hash(PARSED[0], PARSED[2])})
    rec['dual_counts'] = dual.finish()
    return rec


def _b(x): return BoolVal(x) if isinstance(x, bool) else x


def _conj(pc):
    pc = [_b(x) for x in pc]
    return BoolVal(True) if not pc else (pc[0] if len(pc) == 1 else And(*pc))


def _seq_val(units):
    us = [Unit(BitVecVal(u, 16)) for u in units]
    return Empty(SEQ) if not us else (us[0] if len(us) == 1 else Concat(*us))


def model_check(RA, RB, consts, tt, rt, cases, outl, real, T, nmax=200):
    """PV4 false-positive guard: the symbolic terms (A = lifted JS, B = printed Rust), evaluated at concrete inputs, must give what REAL node / the REAL compiled Rust exe give.
    Counts: agree / disagree / skipped (a path condition or result still contains an uninterpreted function, a loop cut, or a non-primitive result)."""
    from equiv import decode
    out = {'A': {'agree': 0, 'disagree': 0, 'skip': 0, 'ex': None}, 'B': {'agree': 0, 'disagree': 0, 'skip': 0, 'ex': None}}
    def evalR(R, subs):
        hit = None
        for pc, k, s in R['paths']:
            c = simplify(substitute(_conj(pc), *subs))
            if is_true(c):
                if hit is not None: return None
                hit = (k, s)
            elif not is_false(c): return None
        for c, w in R['cuts']:
            if not is_false(simplify(substitute(_conj(c if isinstance(c, (list, tuple)) else [c]), *subs))): return None
        if hit is None: return None
        k, s = hit
        if k == 'throw': return ['throw', 'x']
        if s[0] != 'prim': return None
        try:
            v = simplify(substitute(s[1], *subs)); nm = v.decl().name()
            if nm == 'bool' and not (is_true(simplify(v.arg(0))) or is_false(simplify(v.arg(0)))): return None
            if nm == 'num' and not is_fp_value(simplify(v.arg(0))): return None
            return decode(v)
        except Exception: return None
    for c, ln, rr in list(zip(cases, outl, real))[:nmax]:
        subs = []; bad_t = False
        for i, (x, v) in enumerate(zip(tt, c)):
            def val(xt, v):
                if xt == 'num': return FPVal(float(v), F64) if v == v else fpNaN(F64)
                if xt == 'str': return _seq_val(units(v))
                if xt == 'bool': return BoolVal(bool(v))
                return None
            if (isinstance(x, tuple) and x[0] == 'opt' and val(x[1], v) is None and v is not None) or (not isinstance(x, tuple) and val(x, v) is None): bad_t = True; break
            if isinstance(x, tuple) and x[0] == 'opt':
                subs.append((Bool('has_p%d' % i), BoolVal(v is not None)))
                if v is not None: subs.append((Const('p%d_v' % i, val(x[1], v).sort()), val(x[1], v)))
            else: subs.append((Const('p%d' % i, val(x, v).sort()), val(x, v)))
        if bad_t: out['A']['skip'] += 1; out['B']['skip'] += 1; continue
        try: e = T.exe_dec(ln, rt)
        except Exception: e = ['bad']
        for side, R, ref in (('A', RA, rr), ('B', RB, e)):
            if ref[0] == 'hang' or ref[0] == 'bad': out[side]['skip'] += 1; continue
            got = evalR(R, subs)
            if got is None: out[side]['skip'] += 1
            elif T.same(got, ref): out[side]['agree'] += 1
            else:
                out[side]['disagree'] += 1
                if out[side]['ex'] is None: out[side]['ex'] = {'args': [T.to_enc(x, v) for x, v in zip(tt, c)], 'model': got, 'real': ref}
    return out


def compile_rs(text, name):
    p = 'data/rustbin2/%s.rs' % name
    open(p, 'w', encoding='utf-8').write(text)
    exe = os.path.abspath('data/rustbin2/%s.exe' % name)
    cp = subprocess.run(['rustc', '--edition', '2021', '-C', 'opt-level=1', '-A', 'warnings', '--extern', 'rtlib=' + os.path.abspath(RTDIR + '/librtlib.rlib'), '-L', os.path.abspath(RTDIR), p, '-o', exe], capture_output=True, text=True)
    return exe if cp.returncode == 0 else None


if mode == 'one':
    # python rust_p2.py one BOUND LIB NAME RS_FILE [TYPES_CSV RET]   -> one JSON line (see API.md)
    lib, nm, rs = sys.argv[3], sys.argv[4], sys.argv[5]
    row = next((r for r in RES if r['lib'] == lib and r['name'] == nm and r['status'] == 'typed-pass'), None)
    types = (json.loads(sys.argv[6]) if sys.argv[6].startswith('[') else sys.argv[6].split(',')) if len(sys.argv) > 6 and sys.argv[6] else (row['types'] if row else None)   # pr1 glue fix: JSON list keeps record types whole
    ret = sys.argv[7] if len(sys.argv) > 7 else (row['retType'] if row else None)
    idx = next((k for k, f in enumerate(D['funcs']) if f['lib'] == lib and f['name'] == nm), None)
    rec = {'lib': lib, 'name': nm, 'bound': bound}
    try:
        if idx is None or types is None: raise Unsupported('function not in the lifted set / types unknown')
        text = open(rs, encoding='utf-8-sig').read()
        exe = compile_rs(text, 'one_%s_%s' % (lib, re.sub(r'\W', '_', nm)))
        if exe is None: raise Unsupported('the Rust file does not compile')
        prove_one({'lib': lib, 'name': nm, 'types': types, 'retType': ret}, idx, text, exe, rec)
    except Unsupported as e: rec['final'] = 'UNKNOWN'; rec['why'] = 'unsupported: ' + str(e)[:150]
    except Exception as e: rec['final'] = 'UNKNOWN'; rec['why'] = 'error: ' + traceback.format_exc().splitlines()[-1][:150]
    print('P2RESULT ' + json.dumps({'verdict': rec['final'].replace('FALSE-PROOF', 'UNKNOWN'), 'bounds': ('loops run at most %d iterations; inputs = the declared types' % bound) if rec['final'] == 'BOUNDED' else None,
        'counterexample': rec.get('counterexample'), 'why': rec.get('why') or rec.get('note'), 'tests': rec.get('tests')}, default=str))
    sys.exit(0)
out = []
outp = 'data/p2out/rust_%s%s.json' % (mode, os.environ.get('P2TAG', ''))
SKIP = set(os.environ.get('P2SKIP', '').split(','))
for row in RES:
    if row['status'] != 'typed-pass': continue
    if only and only != row['name']: continue
    if row['name'] in SKIP: continue
    if os.environ.get('P2ONLY') and row['name'] not in os.environ['P2ONLY'].split(','): continue
    if os.environ.get('SHARD') and (RES.index(row) % 2) != int(os.environ['SHARD']): continue
    lib, nm = row['lib'], row['name']
    idx = next((k for k, f in enumerate(D['funcs']) if f['lib'] == lib and f['name'] == nm), None)
    base = '%s/%s__%s' % (RDIR, lib, re.sub(r'\W', '_', nm))
    if idx is None or not os.path.exists(base + '.rs'): continue
    text = open(base + '.rs', encoding='utf-8-sig').read()
    exe0 = os.path.abspath('%s/%s__%s.exe' % (T3DIR, lib, re.sub(r'\W', '_', nm)))
    variants = [('orig', text, exe0, None)]
    if mode == 'plant':
        rnd = random.Random(idx); seen = set(); variants = []
        for k in range(nplant * 3):
            m = mutate(text, rnd)
            if m is None: break
            if m[1] in seen: continue
            seen.add(m[1]); variants.append(('plant:' + m[1], m[0], None, m[1]))
            if len(variants) >= nplant: break
    for vi, (kind, t, exe, rule) in enumerate(variants):
        rec = {'lib': lib, 'name': nm, 'i': idx, 'kind': kind, 'types': row['types'], 'ret': row['retType'], 'bound': bound}
        t0 = time.time()
        try:
            if exe is None:
                exe = compile_rs(t, '%s__%s_%d' % (lib, re.sub(r'\W', '_', nm), vi))
                if exe is None: rec['final'] = 'UNKNOWN'; rec['why'] = 'mutant did not compile'; out.append(rec); continue
            prove_one(row, idx, t, exe, rec)
        except Unsupported as e:
            rec['final'] = 'UNKNOWN'; rec['why'] = 'unsupported: ' + str(e)[:100]
        except Exception as e:
            rec['final'] = 'UNKNOWN'; rec['why'] = 'error: ' + traceback.format_exc().splitlines()[-1][:160]
        rec['secs'] = round(time.time() - t0, 1)
        out.append(rec)
        print(lib, nm, kind, rec['final'], rec.get('why', ''), rec.get('domain'), rec.get('active_cuts'), 'tests-diff', (rec.get('tests') or {}).get('diff'), rec['secs'], flush=True)
        json.dump(out, open(outp, 'w'), default=str)
json.dump(out, open(outp, 'w'), default=str)
