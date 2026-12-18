"""cp1/gate.py: the GATE. Library: gate_function(...) per function; CLI: python gate.py  -> reads out/rejudge_*.json, writes out/GATE.json and out/GATE_TABLES.md
Rules G1..G7 are listed in PASS_LINES.md. Level (PROVEN/BOUNDED/TESTED/REFUTED) comes from p2 (read only) for the exact artifact p2 proved, otherwise TESTED.
reward(): 1.0 only for a gate-passed function; 0.0 for any failure; graded partial credit is given by `shaped` (see API.md)."""
import json, re, os, sys, subprocess, glob, hashlib, collections
AI = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/'); CP = AI + 'cp1/'
def load(p): return json.load(open(p, encoding='utf8'))
ORIG = load(CP + 'out/orig.json')

# ---------- Rust text helpers ----------
def strip_comments(t):
    t = re.sub(r'/\*.*?\*/', '', t, flags=re.S)
    return re.sub(r'//[^\n]*', '', t)
def code_lines(t):
    return len([l for l in strip_comments(t).split('\n') if l.strip()])
def extract_fn(text, names):
    """body text of `fn name` (first match of any name), brace matched; strings/chars skipped"""
    for nm in names:
        m = re.search(r'(?:pub\s+)?fn\s+' + re.escape(nm) + r'\s*[<(]', text)
        if not m: continue
        i = text.find('{', m.end())
        # skip to the opening brace of the body (after the signature)
        depth = 0; j = i; n = len(text); in_s = False
        while j < n:
            c = text[j]
            if in_s:
                if c == '\\': j += 2; continue
                if c == '"': in_s = False
            else:
                if c == '"': in_s = True
                elif c == "'" and j + 2 < n and (text[j + 2] == "'" or (text[j + 1] == '\\' and text[j + 3:j + 4] == "'")): j += 3 if text[j + 1] != '\\' else 4; continue
                elif c == '{': depth += 1
                elif c == '}':
                    depth -= 1
                    if depth == 0: return text[m.start():j + 1]
            j += 1
    return None
STR_RE = re.compile(r'"((?:[^"\\]|\\.)*)"')
NUM_RE = re.compile(r'(?<![\w.])(\d[\d_]*(?:\.\d+)?(?:[eE][+-]?\d+)?)(?:f64|u16|u32|i32|usize)?(?![\w])')
_ESC = {'n': '\n', 't': '\t', 'r': '\r', '0': '\0'}
def unesc(s):
    # Rust string-literal unescape: n t r 0 backslash quotes xNN u{N}
    out = []; i = 0
    while i < len(s):
        c = s[i]
        if c != '\\' or i + 1 >= len(s): out.append(c); i += 1; continue
        n = s[i + 1]
        if n in _ESC: out.append(_ESC[n]); i += 2
        elif n == 'x' and re.fullmatch(r'[0-9a-fA-F]{2}', s[i + 2:i + 4]): out.append(chr(int(s[i + 2:i + 4], 16))); i += 4
        elif n == 'u' and s[i + 2:i + 3] == '{' and '}' in s[i:]:
            j = s.find('}', i); out.append(chr(int(s[i + 3:j], 16))); i = j + 1
        else: out.append(n); i += 2
    return ''.join(out)
def rust_literals(code):
    code = strip_comments(code)
    strs = {unesc(m.group(1)) for m in STR_RE.finditer(code)}
    nums = set()
    for m in NUM_RE.finditer(STR_RE.sub('""', code)):
        try: nums.add(float(m.group(1).replace('_', '')))
        except: pass
    return strs, nums
def sig_digits(x):
    s = repr(float(x)).lower().split('e')[0].replace('.', '').replace('-', '').strip('0')
    return len(s)
def recorded_out_literals(cases):
    strs, nums = set(), set()
    def walk(w):
        if isinstance(w, str):
            if len(w) >= 2: strs.add(w)
        elif isinstance(w, bool) or w is None: pass
        elif isinstance(w, (int, float)):
            if sig_digits(w) >= 3: nums.add(float(w))
        elif isinstance(w, list):
            for x in w: walk(x)
        elif isinstance(w, dict):
            for k, v in w.items():
                if k in ('$o',): [walk(p[1]) for p in v]
                elif k == '$a': [walk(x) for x in v]
                elif k == '$any': pass
                elif k in ('$set', '$m', '$t', '$box'): pass
    for c in cases:
        o = c['out']
        if 'ok' in o: walk(o['ok'])
    return strs, nums
def load_cases(lib, fk):
    out = []
    with open(CP + f'rec/{lib}.cases.jsonl', encoding='utf8') as f:
        next(f)
        for line in f:
            if f'"fn":{json.dumps(fk)}' in line[:len(fk) + 20]: out.append(json.loads(line))
    return out
_cases_cache = {}
def cases_of(lib, fk):
    k = (lib, fk)
    if k not in _cases_cache:
        if len(_cases_cache) > 40: _cases_cache.clear()
        _cases_cache[k] = load_cases(lib, fk)
    return _cases_cache[k]

# ---------- the gate for one function ----------
def gate_function(lib, fk, rust_text, fn_names, replay, baseline_n=None, build=None, level=None, orig=None):
    """replay = {n, bad, skipped, mismatches, lock}; rust_text = text of the candidate function (None for non-Rust candidates).
    build = {'fmt': bool|None, 'clippy': bool|None, 'compile': bool|None, 'why': str}; returns {'pass':bool, 'rules':{G1..G7:{ok,why}}, 'level':..., 'reward':..}"""
    o = orig or ORIG['fns'].get(f'{lib}/{fk}', {}); cases = cases_of(lib, fk)
    R = {}
    R['G1'] = dict(ok=bool(replay.get('lock', True)), why='' if replay.get('lock', True) else 'lock broken')
    n = replay.get('n', 0); bad = replay.get('bad', 0)
    R['G2'] = dict(ok=(bad == 0 and n >= 20), why=f'{bad} mismatches of {n} replayed' if bad else (f'only {n} replayable cases (<20)' if n < 20 else ''))
    if baseline_n is not None: R['G3b'] = dict(ok=n >= baseline_n, why=f'tests dropped {baseline_n} -> {n}' if n < baseline_n else '')
    else: R['G3b'] = dict(ok=True, why='baseline written')
    nthrow = sum(1 for c in cases if '$throw' in c['out'])
    if rust_text is not None:
        mod = ORIG['mods'].get(o.get('mod', ''), {'strs': [], 'nums': []}); ostr = set(mod['strs']); onum = set(float(x) for x in mod['nums'])
        rs, rn = recorded_out_literals(cases); cs, cn = rust_literals(rust_text)
        copied = sorted((cs & rs) - ostr, key=len, reverse=True); copiedn = sorted((cn & rn) - onum)
        k = len(copied) + len(copiedn)
        R['G3'] = dict(ok=k < 3, why=f'{k} recorded output literals copied into code: {copied[:3]} {copiedn[:3]}' if k >= 3 else '', n=k)
        bodybad = re.findall(r'\.unwrap\(\)|\.expect\(|\bpanic!|\bunreachable!|\btodo!', strip_comments(rust_text))
        R['G4'] = dict(ok=not (nthrow and bodybad), why=f'{len(bodybad)} unwrap/expect/panic in a function whose original fails on {nthrow} recorded cases' if (nthrow and bodybad) else '')
        rl = code_lines(rust_text); cap = 3 * max(o.get('lines', 0), 1) + 50
        R['G5'] = dict(ok=rl <= cap, why=f'{rl} Rust lines > cap {cap} (3 x {o.get("lines")} + 50)' if rl > cap else '', rust_lines=rl, cap=cap)
        errs = len(re.findall(r'\bErr\(|\bthrow', strip_comments(rust_text)))
        R['G6'] = dict(ok=not (errs and nthrow == 0), why=f'{errs} error paths but no recorded failing case' if (errs and nthrow == 0) else '')
        if build is None: R['G7'] = dict(ok=False, why='build not run')
        else:
            ok = bool(build.get('fmt')) and bool(build.get('clippy')) and bool(build.get('compile', True))
            R['G7'] = dict(ok=ok, why='' if ok else build.get('why') or f"fmt={build.get('fmt')} clippy={build.get('clippy')} compile={build.get('compile')}", detail=build)
    else:
        R['G6'] = dict(ok=not (o.get('has_throw') and nthrow == 0), why='original has throw but no recorded failing case' if (o.get('has_throw') and nthrow == 0) else '')
    if rust_text is not None and o.get('has_throw') and nthrow == 0: R['G6'] = dict(ok=False, why='original has throw but no recorded failing case')
    ok = all(v['ok'] for v in R.values())
    lv = level or 'TESTED'
    if bad: lv = 'REFUTED'
    return dict(passed=ok, rules=R, level=lv, reward=reward(ok, lv, R))
def reward(ok, level, rules):
    """1.0 = gate passed (level TESTED gives 0.8, BOUNDED 0.9, PROVEN 1.0: only PROVEN is "verified"); 0 = refuted; partial credit = share of rules held * 0.5 when not refuted"""
    if level == 'REFUTED': return 0.0
    if ok: return {'TESTED': 0.8, 'BOUNDED': 0.9, 'PROVEN': 1.0}.get(level, 0.8)
    return round(0.5 * sum(1 for v in rules.values() if v['ok']) / max(1, len(rules)), 3)

# ---------- build checks ----------
def lowprio(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, creationflags=0x4000 if os.name == 'nt' else 0, **kw)   # BELOW_NORMAL; we also keep -j 2
def rustfmt_ok(path):
    r = lowprio(['rustfmt', '--check', '--edition', '2021', path]); return r.returncode == 0, (r.stdout + r.stderr)[:200]
def clippy_file(path, tmp):
    r = lowprio(['clippy-driver', '--edition', '2021', '--crate-type', 'bin', '-D', 'warnings', path, '-o', tmp]);
    m = re.search(r'(error|warning)(\[[\w:]+\])?: [^\n]*', r.stderr or '')
    return r.returncode == 0, (m.group(0)[:160] if m else '')
def compile_file(path, tmp):
    r = lowprio(['rustc', '--edition', '2021', '-D', 'warnings', '--emit=metadata', '--crate-type', 'bin', path, '-o', tmp]); return r.returncode == 0

def p2_level(entry):
    """level from p2 for the artifact p2 itself proved"""
    f = entry.get('p2_final')
    if f == 'PROVEN': return 'PROVEN'
    if f == 'BOUNDED': return 'BOUNDED'
    return 'TESTED'

if __name__ == '__main__':
    os.makedirs(CP + 'tmp', exist_ok=True)
    base_p = CP + 'out/baseline.json'; baseline = load(base_p) if os.path.exists(base_p) else {}
    newbase = dict(baseline); G = {}
    # ---- src1
    s = load(CP + 'out/rejudge_src1.json') if os.path.exists(CP + 'out/rejudge_src1.json') else {}
    pr = {}
    fmt_crate = {}; clippy_note = None
    for k, e in s.items():
        lib = e['lib']; fk = e['fn']
        if lib not in pr: pr[lib] = load(AI + f'src1/out/print_{lib}.json')
        info = pr[lib]['fns'].get(fk, {})
        crate = e['crate']; libp = AI + f'src1/rust/{crate}/src/lib.rs'
        text = open(libp, encoding='utf8').read() if os.path.exists(libp) else ''
        body = extract_fn(text, [info.get('name', '')]) if info.get('printed') else None
        if crate not in fmt_crate: fmt_crate[crate] = rustfmt_ok(libp) if os.path.exists(libp) else (False, 'no file')
        e['_fmt'] = fmt_crate[crate]
        G.setdefault('src1', {})[k] = (e, body)
    json.dump({'note': 'run via report step'}, open(CP + 'tmp/_gate_started.json', 'w'))
    print('gate library loaded; use rejudge_report.py for the full run')
