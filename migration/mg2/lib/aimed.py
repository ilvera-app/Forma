"""aimed.py (W1): AIMED INPUTS from a real function's own source: string literals, regex characters, number literals (+-1, x2, neg).
inputs are table rows (wire) where one parameter at a time is replaced by an aimed value; works for str / num / any-union / list parameters."""
import re, os, json, sys
A = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/')
import glob
_src = {}
def source(repo, file, name):
    if not _src:
        for f in glob.glob((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/mg1/out/src/*.json')):
            _src.update(json.load(open(f, encoding='utf8')))
    return _src.get(repo + '|' + file + '|' + name)
BS = chr(92)
STR_RE = re.compile("'((?:[^'" + BS + BS + "\\n]|" + BS + BS + ".)*)'|\"((?:[^\"" + BS + BS + "\\n]|" + BS + BS + ".)*)\"|`((?:[^`" + BS + BS + "]|" + BS + BS + ".)*)`")
RX_RE = re.compile("(?<![\\w.])/((?:[^/\\n" + BS + BS + "\\[]|" + BS + BS + ".|\\[(?:[^\\]" + BS + BS + "]|" + BS + BS + ".)*\\])+)/[gimsuy]*")
def lits(src):
    S = set(); N = set()
    for m in STR_RE.finditer(src):
        s = next(g for g in m.groups() if g is not None)
        s = s.replace(BS + 'n', '\n').replace(BS + 't', '\t')
        S.add(s)
    for m in RX_RE.finditer(src):
        body = m.group(1)
        for ch in set(re.sub(BS + BS + "[a-zA-Z]|[" + BS + BS + "\\[\\]\\(\\)\\*\\+\\?\\|\\^\\$]", '', body)): S.add(ch)
        for ch in re.findall(BS + BS + "([^a-zA-Z0-9])", body): S.add(ch)
        for k, v in {'\\s': ' ', '\\d': '7', '\\w': 'a', '\\n': '\n', '\\t': '\t', '\\b': ' '}.items():
            if k in body: S.add(v)
    for m in re.finditer(r'\.([A-Za-z_]\w{2,11})(?!\s*\()', src): S.add(m.group(1))      # MG1: property names read by the function (options.stringify) are aimed keys
    for m in re.finditer(r'(?<![\w.])-?\d+(?:\.\d+)?', src): N.add(float(m.group(0)))
    S2 = set()
    for s in S:
        if len(s) <= 12: S2.add(s)
        for ch in s[:6]: S2.add(ch)
    return sorted(S2), sorted(N)[:40]

def kind(k):
    """parameter sort key -> (takes_str, takes_num, list_of_str, list_of_num)"""
    s = k == 'str' or (k.startswith('U<') and 'str' in k); n = k == 'num' or (k.startswith('U<') and 'num' in k)
    ls = k == 'L<str>' or (k.startswith('U<') and 'L<str>' in k) or (k.startswith('L<U<'))
    ln = k == 'L<num>' or (k.startswith('U<') and 'L<num>' in k) or (k.startswith('L<U<'))
    return s, n, ls, ln

def build(scope_keys, rows_in, S, N, cap=7000):
    """rows_in: wire input rows of the table (use the first 6). returns list of wire input rows."""
    out = []; seen = set()
    def add(x):
        k = json.dumps(x, sort_keys=True)
        if k not in seen: seen.add(k); out.append(x)
    for row in rows_in[:4]:
        for i, k in enumerate(scope_keys):
            s, n, ls, ln = kind(k)
            vals = []
            if s:
                for t in S: vals += [t, 'a' + t + 'b', t + t, 'x ' + t, t + ' ']
            if s:
                import random as _r
                rr2 = _r.Random(i * 13 + 5); chars = sorted(set(c for t in S for c in t if len(c) == 1))[:14] + ['a', 'b', '0', '1', ' ']
                chars = list(dict.fromkeys(chars))
                for _ in range(900): vals.append(''.join(rr2.choice(chars) for _ in range(rr2.randint(0, 9))))
            if s:
                import random as _r
                rr = _r.Random(i * 7 + len(S)); pool = S[:30] + ['a', 'b', '.', ' ']
                for _ in range(200):
                    vals.append(''.join(rr.choice(pool) for _ in range(rr.randint(2, 5))))
            if n:
                for v in N: vals += [v, v + 1, v - 1, -v, v * 2]
            if ls:
                for t in S[:25]: vals += [[t], [t, 'a'], ['a', t, t]]
            if ln:
                for v in N[:25]: vals += [[v], [v, 1], [0, v, v]]
            for v in vals:
                x = list(row); x[i] = v; add(x)
    # two-parameter combination: first two str params both aimed
    sidx = [i for i, k in enumerate(scope_keys) if kind(k)[0]]
    if len(sidx) >= 2 and rows_in:
        for t in S[:12]:
            for u in S[:12]:
                x = list(rows_in[0]); x[sidx[0]] = t; x[sidx[1]] = u; add(x)
    return out[:cap]

# ---------------- MG2: aimed OBJECT-FIELD inputs: objects carrying the field names the code reads, with both truth values (and 0 / 1 / 'a' / '')
SKIPF = set('length prototype constructor exports default push pop slice join map filter reduce keys values entries call apply bind indexOf includes toString hasOwnProperty then catch forEach concat sort replace split trim test match min max floor ceil abs round'.split())
FIELD_RE = re.compile(r'(?<![\w$.])[A-Za-z_$][\w$]*\.([A-Za-z_$][\w$]*)(?!\s*[\w$(])(?!\()')
def fields_of(src):
    fs = []
    for m in re.finditer(r'(?<![\w$])[A-Za-z_$][\w$]*\.([A-Za-z_$][\w$]*)\b(?!\s*\()', src):
        f = m.group(1)
        if f not in SKIPF and f not in fs: fs.append(f)
    for m in re.finditer(r"\[\s*'([A-Za-z_$][\w$]*)'\s*\]", src):
        if m.group(1) not in fs: fs.append(m.group(1))
    return fs[:12]
def objfield(ks, rows_in, src, cap=2500):
    fs = fields_of(src or '')
    if not fs: return []
    out = []; seen = set()
    def add(r):
        k = json.dumps(r, sort_keys=True)
        if k not in seen and len(out) < cap: seen.add(k); out.append(r)
    for i, k in enumerate(ks):
        if k != 'obj': continue
        nob = len(fs) * 6 + (len(fs) * (len(fs) - 1) // 2) * 4 + 2
        for row in rows_in[:max(3, min(30, cap // max(nob, 1)))]:
            objs = []
            for f in fs:
                for v in (True, False, 0, 1, 'a', ''): objs.append({f: v})
            for a in range(len(fs)):
                for b in range(a + 1, len(fs)):
                    for v1 in (True, False):
                        for v2 in (True, False): objs.append({fs[a]: v1, fs[b]: v2})
            objs.append({f: True for f in fs}); objs.append({f: False for f in fs})
            for o in objs:
                r = list(row); r[i] = {'$rec': o}; add(r)
    return out
