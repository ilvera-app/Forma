"""ck1/lib/modlits.py: AIMED INPUT MATERIAL from the WHOLE MODULE (not only the function): every string / regex / number literal of the file and of the
relative files it imports (2 levels). Regexes are taken apart: character classes (members, range ends and their neighbours), escapes (\\n \\r \\t \\xHH \\uHHHH \\s \\d \\w),
special characters, literal pieces. Plus the fixed kinds that real code trips over: whitespace kinds, NBSP, unicode (surrogates, combining marks, line separators), signs.
returns (strs, nums, info)"""
import re, os, json
ROOT = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/ck1/repos/')
BS = chr(92)
FIXED_STR = ['', ' ', '  ', '\t', '\n', '\r', '\r\n', '\n\n', '\v', '\f', '\u00a0', '\u2028', '\u2029', '\ufeff', '\u200b', '\u3000', '\u1680', '\u2003',
             '\0', '\ud83d', '\ude00', '\ud83d\ude00', '\ude00\ud83d', '\ud800', '\udbff', '\udc00', '\udfff', '\u0301', 'e\u0301', 'a\u0300b', '\u00e9', '\u00df', '\u0130', '\u212a',
             '\u4e2d', '\U0001F600', 'A', 'a', 'Z', 'z', '0', '9', '-', '+', '.', ',', '_', '/', BS, '"', "'", '`', '~', '~0', '~1', '%', '%20', '&', '=', '#', '?', '*', '[', ']', '{', '}', '(', ')', '<', '>', '|', '^', '$', ':', ';', '@', '!',
             '-1', '+1', '1e3', '0x1f', 'NaN', 'Infinity', 'null', 'undefined', 'true', 'false', '__proto__', 'constructor', 'prototype', 'toString', 'hasOwnProperty']
FIXED_NUM = [0, -0.0, 1, -1, 2, 0.5, -0.5, 10, 31, 32, 63, 64, 127, 128, 255, 256, 65535, 65536, 2 ** 31 - 1, 2 ** 31, 2 ** 32 - 1, 2 ** 32, 2 ** 53 - 1, 2 ** 53, 1e21, -1e21, 1e-7,
             0xD7FF, 0xD800, 0xDBFF, 0xDC00, 0xDFFF, 0xE000, 0x10FFFF, 0x110000, float('nan'), float('inf'), float('-inf'), 5e-324, 1.7976931348623157e308]
STR_RE = re.compile(r"""'((?:[^'\\\n]|\\.)*)'|"((?:[^"\\\n]|\\.)*)"|`((?:[^`\\]|\\.)*)`""")
RX_RE = re.compile(r"(?<![\w$)\].])/((?:[^/\n\\\[]|\\.|\[(?:[^\]\\]|\\.)*\])+)/([gimsuyd]*)")
CLS_RE = r"\[(?:[^\]\\]|\\.)*\]"
CLS_IN = r"\[\^?((?:[^\]\\]|\\.)*)\]"
ESC = {'n': '\n', 'r': '\r', 't': '\t', 'v': '\v', 'f': '\f', 'b': '\b', '0': '\0', 's': ' ', 'd': '7', 'w': 'a', 'S': 'x', 'D': 'x', 'W': '-', 'B': 'x'}

def unesc(s):
    out = []; i = 0
    while i < len(s):
        c = s[i]
        if c == BS and i + 1 < len(s):
            n = s[i + 1]
            if n == 'u' and i + 5 < len(s) + 0 and re.match(r'[0-9a-fA-F]{4}', s[i + 2:i + 6]): out.append(chr(int(s[i + 2:i + 6], 16))); i += 6; continue
            if n == 'u' and s[i + 2:i + 3] == '{':
                m = re.match(r'\{([0-9a-fA-F]+)\}', s[i + 2:])
                if m: out.append(chr(min(int(m.group(1), 16), 0x10FFFF))); i += 2 + len(m.group(0)); continue
            if n == 'x' and re.match(r'[0-9a-fA-F]{2}', s[i + 2:i + 4]): out.append(chr(int(s[i + 2:i + 4], 16))); i += 4; continue
            out.append(ESC.get(n, n) if n in 'nrtvfb0' else n); i += 2; continue
        out.append(c); i += 1
    return ''.join(out)

def class_members(body):
    """members of a [...] class body: single chars, range ends, range neighbours, middle"""
    res = set(); i = 0; items = []
    while i < len(body):
        c = body[i]
        if c == BS and i + 1 < len(body):
            n = body[i + 1]
            if n in 'dDwWsSbB':
                items.append(('cls', n)); i += 2; continue
            if n == 'u' and re.match(r'[0-9a-fA-F]{4}', body[i + 2:i + 6]): items.append(('ch', chr(int(body[i + 2:i + 6], 16)))); i += 6; continue
            if n == 'x' and re.match(r'[0-9a-fA-F]{2}', body[i + 2:i + 4]): items.append(('ch', chr(int(body[i + 2:i + 4], 16)))); i += 4; continue
            items.append(('ch', ESC.get(n, n) if n in 'nrtvfb0' else n)); i += 2; continue
        items.append(('ch', c)); i += 1
    j = 0
    while j < len(items):
        k, v = items[j]
        if k == 'cls':
            for x in {'d': '09', 'D': 'a ', 'w': 'aZ_9', 'W': '-. ', 's': ' \t\n\r\v\f\u00a0\u2028\ufeff', 'S': 'a1', 'b': ' ', 'B': 'a'}[v]: res.add(x)
        elif j + 2 < len(items) and items[j + 1] == ('ch', '-') and items[j + 2][0] == 'ch':
            a, b = ord(v), ord(items[j + 2][1])
            for cp in {a, b, a - 1, b + 1, (a + b) // 2, a + 1, b - 1}:
                if 0 <= cp <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF): res.add(chr(cp))
            j += 3; continue
        else:
            res.add(v)
            o = ord(v)
            for cp in (o - 1, o + 1):
                if 0 <= cp < 0xD800: res.add(chr(cp))
        j += 1
    return res

def regex_parts(body):
    S = set()
    # classes
    for m in re.finditer(CLS_IN, body):
        S |= class_members(m.group(1))
    rest = re.sub(CLS_RE, ' ', body)
    for m in re.finditer(BS + BS + r'(u[0-9a-fA-F]{4}|x[0-9a-fA-F]{2}|.)', rest):
        e = m.group(1)
        if e[0] == 'u' and len(e) == 5: S.add(chr(int(e[1:], 16)))
        elif e[0] == 'x' and len(e) == 3: S.add(chr(int(e[1:], 16)))
        elif e in ESC: S.add(ESC[e])
        elif e == 's': S |= {' ', '\t', '\n', '\r', '\u00a0'}
        else: S.add(e)
    for ch in re.sub(BS + BS + '.', '', rest):
        if ch not in '()|*+?{}^$.': S.add(ch)
        elif ch in '.^$|*+?': S.add(ch)
    # literal pieces (alternatives / runs)
    for piece in re.split(r'[()|]', re.sub(BS + BS + '.', ' ', rest)):
        piece = re.sub(r'[*+?{}^$.]', '', piece).strip()
        if 1 < len(piece) <= 14: S.add(piece)
    for alt in re.split(r'\|', unesc(re.sub(r'[()^$*+?]', '', rest))):
        if 1 < len(alt) <= 14: S.add(alt)
    return S

def imports(src):
    r = []
    for m in re.finditer(r'''(?:require\(\s*|from\s+|import\s+)['"](\.{1,2}/[^'"]+)['"]''', src): r.append(m.group(1))
    return r

def read_mod(lib, file, seen, depth=0):
    base = ROOT + lib + '/package/'
    p = os.path.normpath(os.path.join(base, file)).replace(os.sep, '/')
    cands = [p, p + '.js', p + '.mjs', p + '/index.js']
    for c in cands:
        if os.path.isfile(c) and c not in seen:
            seen.add(c)
            try: src = open(c, encoding='utf8', errors='replace').read()
            except Exception: return []
            out = [src]
            if depth < 2:
                for im in imports(src):
                    rel = os.path.normpath(os.path.join(os.path.dirname(file), im)).replace(os.sep, '/')
                    out += read_mod(lib, rel, seen, depth + 1)
            return out
    return []

_cache = {}
def harvest(lib, file):
    key = (lib, file)
    if key in _cache: return _cache[key]
    srcs = read_mod(lib, file, set()); S = set(); N = set(); nrx = 0
    for src in srcs:
        src = re.sub(r'/\*.*?\*/', ' ', src, flags=re.S)
        src = re.sub(r'(?m)^\s*//.*$', ' ', src)
        for m in RX_RE.finditer(src):
            nrx += 1; S |= regex_parts(m.group(1))
        for m in STR_RE.finditer(src):
            s = next(g for g in m.groups() if g is not None); raw = s; s = unesc(s)
            if ('[' in s or '(' in s and '|' in s or '\\\\' in raw) and len(raw) < 200:   # a string that is built into a RegExp: take it apart too
                try: S |= regex_parts(s if '\\\\' not in raw else raw.replace('\\\\\\\\', '\\\\'))
                except Exception: pass
            if len(s) <= 40: S.add(s)
            for ch in s[:8]: S.add(ch)
            for w in re.split(r'\s+', s):
                if 0 < len(w) <= 14: S.add(w)
        for m in re.finditer(r'(?<![\w.])-?(?:0[xX][0-9a-fA-F]+|\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)', src):
            t = m.group(0)
            try: N.add(float(int(t, 16)) if 'x' in t.lower() else float(t))
            except Exception: pass
        for m in re.finditer(r'\.([A-Za-z_]\w{2,14})(?!\s*\()', src): S.add(m.group(1))
        for m in re.finditer(r'\.(?:charCodeAt|codePointAt)\(', src): N |= {0xD800, 0xDBFF, 0xDC00, 0xDFFF}
    S |= set(FIXED_STR); N |= set(x for x in FIXED_NUM if x == x and abs(x) != float('inf'))
    # char codes of every single char seen (code-based functions) +-1
    for ch in [s for s in S if len(s) == 1]:
        o = ord(ch)
        for d in (-1, 0, 1): N.add(float(o + d))
    for v in list(N):
        if abs(v) < 1e15: N |= {v + 1, v - 1}
    strs = sorted(S, key=lambda s: (len(s), s)); nums = sorted(x for x in N if x == x)
    info = dict(files=len(srcs), regexes=nrx, nstr=len(strs), nnum=len(nums))
    _cache[key] = (strs, nums, info)
    return _cache[key]

def splices(strs, base_inputs, cap=3000, seed=11):
    """strings built from module pieces and from table inputs: insert / replace / wrap at start, middle, end"""
    import random
    R = random.Random(seed); out = []; seen = set()
    def add(x):
        if x not in seen and len(x) <= 80: seen.add(x); out.append(x)
    pieces = [s for s in strs if len(s) <= 6]
    for b in base_inputs[:8]:
        for t in pieces:
            add(t + b); add(b + t); add(b[:len(b) // 2] + t + b[len(b) // 2:]); add(t + b + t)
            if b: add(t + b[1:]); add(b[:-1] + t)
    for t in pieces:
        add(t); add('a' + t + 'b'); add(t + t); add(' ' + t); add(t + ' '); add(t + '\n'); add('\n' + t)
    for _ in range(cap):
        add(''.join(R.choice(pieces) for _ in range(R.randint(1, 6))))
    return out[:cap * 3]
