"""A = lifted original (JS meaning, params typed as the printer inferred), B = printed Rust (parsed, Rust meaning).
usage: python rust_prove.py [bound] [name]"""
import lowprio, sys, json, os, re, struct, random, subprocess, time, traceback
from sem import *
import engine
from engine import run_function, Unsupported
from equiv import typed_params, check_equiv, base_consts
from rust2 import rust_run
from modelcheck import ground_snap

bound = int(sys.argv[1]) if len(sys.argv) > 1 else 4
only = sys.argv[2] if len(sys.argv) > 2 else None
D = json.load(open('data/terms.json', encoding='utf-8'))
RR = json.load(open('C:/Users/ilver/Desktop/AI/lw1/out/rust_results.json', encoding='utf-8'))
RUSTDIR = 'C:/Users/ilver/Desktop/AI/lw1/out/rust'
os.makedirs('data/out', exist_ok=True)
NUMS = [0.0, -0.0, 1.0, 2.0, 3.0, -1.0, 0.5, -0.5, 2.5, -2.5, 10.0, 100.0, 180.0, 181.0, -181.0, 360.0, 365.0, 1e10, -1e10, 55295.0, 55296.0, 56319.0, 56320.0,
        57343.0, 57344.0, 65535.0, 4.0, 5.0, 48.0, 57.0, 58.0, float('nan'), float('inf'), float('-inf'), 90.0, 91.0, -91.0, 1e300, 5e-324, 0.1,
        6.283185307179586, 3.141592653589793, -3.141592653589793, 9.5, 1e21, 2147483648.0, 4294967296.0]
STRS = ['', 'a', 'b', '12', '0', '9', 'x0', '1a', '\ud800', '\udc00', 'a\ud800', '𐀀', 'abc', 'abd', 'ab', 'cab', ' ', '*', 'x', 'X', 'abcabc', 'ca', 'bca',
        'hello', 'u', 'e', '😀', 'a\udc00']


def rnd_num(r):
    if r.random() < 0.55: return r.choice(NUMS)
    if r.random() < 0.5: return r.uniform(-400, 400)
    return struct.unpack('<d', struct.pack('<Q', r.getrandbits(64)))[0]


def rnd_str(r):
    if r.random() < 0.6: return r.choice(STRS)
    return ''.join(r.choice('abcxyz𐀀􏿿0123 ') for _ in range(r.randint(0, 6)))


def units(s):
    b = s.encode('utf-16-le', 'surrogatepass')
    return [b[i] | (b[i + 1] << 8) for i in range(0, len(b), 2)]


def hexf(x): return 'NaN' if x != x else '%016x' % struct.unpack('<Q', struct.pack('<d', x))[0]


def enc_arg(t, v):
    if t == 'f64': return hexf(v)
    if t == 'bool': return 't' if v else 'f'
    return 's:' + ','.join(str(u) for u in units(v))


def to_enc(t, v):
    if t == 'f64': return ['d', '7ff8000000000000' if v != v else '%016x' % struct.unpack('<Q', struct.pack('<d', v))[0]]
    if t == 'bool': return ['b', bool(v)]
    return ['s', units(v)]


def is_nan_hex(h): return h[:3] in ('7ff', 'fff') and (int(h, 16) & (2 ** 52 - 1)) != 0


def enc_same(a, b):
    if a[0] == 'throw' or b[0] == 'throw': return a[0] == 'throw' and b[0] == 'throw'
    if a[0] != b[0]: return False
    if a[0] == 'd' and is_nan_hex(a[1]) and is_nan_hex(b[1]): return True
    return a[1] == b[1]


def run_exe(exe, lines):
    try:
        p = subprocess.run([exe], input='\n'.join(lines) + '\n', capture_output=True, text=True, timeout=15)
        return p.stdout.split('\n')[:len(lines)]
    except subprocess.TimeoutExpired:
        out = []
        for ln in lines:
            try: out.append(subprocess.run([exe], input=ln + '\n', capture_output=True, text=True, timeout=2).stdout.split('\n')[0])
            except subprocess.TimeoutExpired: out.append('H')
        return out


def real_eval(idx, cases, tag):
    jp = 'data/out/rjobs_%s_%d.json' % (tag, idx)
    json.dump([{'i': idx, 'cases': cases}], open(jp, 'w'))
    subprocess.run(['node', 'real_eval.mjs', jp, jp + '.out'], capture_output=True, timeout=300)
    return json.load(open(jp + '.out'))[0]['res']


def anyerr(R):
    return {'paths': [(pc, k, (('prim', UNDEF) if k == 'throw' else sn)) for pc, k, sn in R['paths']], 'cuts': R['cuts']}


results = []
for row in RR:
    if row['status'] != 'printed-pass': continue
    if only and only != row['name']: continue
    idx = next(k for k, f in enumerate(D['funcs']) if f['lib'] == row['lib'] and f['name'] == row['name'] and f['file'] == row['file'])
    f = D['funcs'][idx]
    base = '%s/%s__%s' % (RUSTDIR, row['lib'], re.sub(r'\W', '_', row['name']))
    text = open(base + '.rs', encoding='utf-8').read()
    entry = re.search(r'match (fn_\w+)\(', text).group(1)
    ptypes = row['params']
    types = [{'f64': 'num', 'S': 'str', 'bool': 'bool'}[t] for t in ptypes]
    rec = {'i': idx, 'lib': row['lib'], 'name': row['name'], 'params': ptypes, 'ret': row['ret']}
    t0 = time.time(); engine.DEADLINE[0] = t0 + 200

    def fail(why):
        rec['final'] = 'UNKNOWN'; rec['why'] = why; results.append(rec); print(rec['name'], rec['final'], why, flush=True)
    try:
        params = typed_params(types)
        RA = run_function(D['progs'][f['abs']], f['fn'], params, bound=bound)
        RB, _ = rust_run(text, entry, types, bound=bound)
    except Unsupported as e:
        fail('unsupported: ' + str(e)); continue
    except Exception as e:
        fail('error: ' + traceback.format_exc().splitlines()[-1][:200]); continue
    eq = check_equiv(anyerr(RA), anyerr(RB), params, timeout_ms=40000)
    rec.update(eq); rec['paths'] = (len(RA['paths']), len(RB['paths']))
    # tests on typed inputs: real node vs compiled Rust
    r = random.Random(idx)
    cases = [[(rnd_num(r) if t == 'f64' else (r.random() < .5) if t == 'bool' else rnd_str(r)) for t in ptypes] for _ in range(260)]
    lines = [' '.join(enc_arg(t, v) for t, v in zip(ptypes, c)) for c in cases]
    os.makedirs('data/rustbin', exist_ok=True)
    exe = 'data/rustbin/%s__%s.exe' % (row['lib'], re.sub(r'\W', '_', row['name']))
    if not os.path.exists(exe):
        cp = subprocess.run(['rustc', '--edition', '2021', '-C', 'opt-level=1', base + '.rs', '-o', exe], capture_output=True, text=True)
        if cp.returncode != 0: fail('rustc failed'); continue
    exe = os.path.abspath(exe)
    outl = run_exe(exe, lines)
    real = real_eval(idx, [[to_enc(t, v) for t, v in zip(ptypes, c)] for c in cases], 'c')

    def exe_enc(line):
        if line.startswith('H'): return ['hang']
        if line.startswith('E'): return ['throw']
        v = line[2:]
        if row['ret'] == 'f64': return ['d', '7ff8000000000000' if v == 'NaN' else v]
        if row['ret'] == 'bool': return ['b', v == 't']
        return ['s', [int(x) for x in v[2:].split(',')] if v[2:] else []]
    ntest = bad = nvals = 0; ex = None
    for c, ln, rr in zip(cases, outl, real):
        e = exe_enc(ln)
        if rr[0] == 'hang' or e[0] == 'hang': continue
        ntest += 1
        if e[0] != 'throw': nvals += 1
        if not enc_same(e, rr):
            bad += 1; ex = ex or {'args': c if not any(isinstance(x, float) and x != x for x in c) else str(c), 'real': rr, 'rust': e}
    rec['test_real_vs_rust'] = {'n': ntest, 'values': nvals, 'diff': bad, 'ex': ex}
    # symbolic models vs compiled Rust on the same inputs
    bs = base_consts(params); mm = {'n': 0, 'match': 0, 'mismatch': 0, 'undet': 0, 'ex': []}
    for c, ln in list(zip(cases, outl))[:100]:
        pairs = []
        for k, (t, v) in enumerate(zip(ptypes, c)):
            if t == 'f64': pairs.append((bs[k], fpNaN(F64) if v != v else dbl(v)))
            elif t == 'bool': pairs.append((bs[k], BoolVal(bool(v))))
            else: pairs.append((bs[k], seq_lit(units(v))))
        e = exe_enc(ln)
        if e[0] == 'hang': continue
        for nm, RX in (('rust', RB), ('js', RA)):
            hit = None
            for pc, kind, sn in RX['paths']:
                g = simplify(substitute(And(*pc), *pairs)) if pc else BoolVal(True)
                if is_true(g): hit = (kind, sn); break
            if hit is None: mm['undet'] += 1; continue
            if hit[0] == 'throw': ok = e[0] == 'throw'
            else:
                gsn = ground_snap(hit[1], pairs)
                if gsn is None: mm['undet'] += 1; continue
                ok = enc_same(gsn, e)
            mm['n'] += 1; mm['match' if ok else 'mismatch'] += 1
            if not ok and len(mm['ex']) < 3: mm['ex'].append([nm, str(c)[:80], str(hit[1])[:60], e])
    rec['model_vs_exe'] = mm
    st = rec.get('status')
    if st == 'diff':
        conf = []
        for w in rec.get('witnesses', []):
            wl = ' '.join(('NaN' if is_nan_hex(x[1]) else x[1]) if x[0] == 'd' else ('t' if x[1] else 'f') if x[0] == 'b' else 's:' + ','.join(map(str, x[1])) for x in w)
            e = exe_enc(run_exe(exe, [wl])[0])
            rr = real_eval(idx, [w], 'w')[0]
            conf.append({'args': w, 'rust': e, 'real': rr, 'differ': not enc_same(e, rr)})
        rec['confirm'] = conf
        rec['final'] = 'REFUTED' if any(c['differ'] for c in conf) else 'UNKNOWN'
    elif st == 'equal':
        if bad: rec['final'] = 'FALSE-PROOF'
        elif rec.get('domain') == 'all' and not rec.get('active_cuts'): rec['final'] = 'PROVEN'
        else: rec['final'] = 'BOUNDED'
    else:
        rec['final'] = 'UNKNOWN'
    rec['secs'] = round(time.time() - t0, 1)
    results.append(rec)
    print(rec['name'], rec['final'], rec.get('active_cuts'), rec['secs'], 'real-vs-rust diff', bad, 'model match/mismatch', mm['match'], mm['mismatch'], flush=True)
    json.dump(results, open('data/out/rust_%s.json' % (only or 'all'), 'w'))
json.dump(results, open('data/out/rust_%s.json' % (only or 'all'), 'w'))

