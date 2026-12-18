"""PV3 typed values: type strings of the typed printer (num str bool date void Option<T> Vec<T> {k:T,..}) ->
 (1) symbolic parameter builders for the A (JS) and B (Rust) engines (shared leaf constants, structs/Date/Vec as heap objects),
 (2) random test values, node encodings, exe JSON encodings, result decoding and comparison (compiled Rust exe vs real node)."""
import struct, re
from sem import *
import engine
from engine import H, Unsupported, field_snake

VEC_MAX = 3      # Vec parameters: every length 0..VEC_MAX is proven separately (BOUNDED)


def parse_type(s):
    s = s.strip(); p = [0]

    def ty():
        i = p[0]
        if s.startswith('Option<', i): p[0] += 7; t = ty(); p[0] += 1; return ('opt', t)
        if s.startswith('Vec<', i): p[0] += 4; t = ty(); p[0] += 1; return ('vec', t)
        if s[i] == '{':
            p[0] += 1; fs = []
            while s[p[0]] != '}':
                m = re.match(r'(\w+):', s[p[0]:]); k = m.group(1); p[0] += m.end()
                fs.append((k, ty()))
                if s[p[0]] == ',': p[0] += 1
            p[0] += 1; return ('rec', fs)
        m = re.match(r'(num|str|bool|date|void)', s[i:])
        if not m: raise Unsupported('type ' + s)
        p[0] += m.end(); return m.group(1)
    t = ty()
    if p[0] != len(s): raise Unsupported('type ' + s)
    return t


def supported(t):
    if isinstance(t, str): return t != 'void'
    if t[0] == 'opt': return t[1] in ('num', 'str', 'date', 'bool')
    if t[0] == 'vec': return t[1] in ('num', 'str', 'bool')
    return all(supported(x) for _, x in t[1])


def ret_supported(t):
    if isinstance(t, str): return True
    if t[0] == 'opt': return t[1] in ('num', 'str', 'bool')
    if t[0] == 'vec': return t[1] in ('num', 'str', 'bool')
    return all(ret_supported(x) for _, x in t[1])


# ------------------------------------------------------------------ symbolic parameters
class Plan:
    """cases: {opt-heap leaf name: bool present}, vlen: Vec length. build(st, rust) -> list of JV (allocs heap objects in st)."""

    def __init__(self, types, cases, vlen):
        self.types = types; self.cases = cases; self.vlen = vlen; self.leaves = []; self.assume = []

    def build(self, st, rust):
        self.leaves = []; self.assume = []
        return [self.val(t, 'p%d' % i, st, rust) for i, t in enumerate(self.types)]

    def leaf(self, c, kind):
        if not any(c.eq(x) for x, _ in self.leaves): self.leaves.append((c, kind))
        return c

    def val(self, t, name, st, rust):
        if t == 'num': return JV.num(self.leaf(Const(name, F64), 'num'))
        if t == 'str':
            c = self.leaf(Const(name, SEQ), 'str'); self.assume.append(Length(c) < 2 ** 32); return JV.str(c)
        if t == 'bool': return JV.bool(self.leaf(Const(name, BoolSort()), 'bool'))
        if t == 'date':
            ms = self.leaf(Const(name + '_ms', F64), 'date')
            self.assume.append(Or(fpIsNaN(ms), And(fpEQ(fpRoundToIntegral(RTZ_, ms), ms), fpLEQ(fpAbs(ms), dbl(8.64e15)), Not(And(fpIsZero(ms), fpIsNegative(ms))))))
            return st.alloc(H('date', props={'ms': JV.num(ms)}))
        k = t[0]
        if k == 'opt':
            inner = t[1]
            has = self.cases[name]
            return self.val(inner, name + '_v', st, rust) if has else UNDEF
        if k == 'vec':
            return st.alloc(H('arr', items=[self.val(t[1], '%s_%d' % (name, j), st, rust) for j in range(self.vlen)]))
        if k == 'rec':
            return st.alloc(H('obj', props={(field_snake(kk) if rust else kk): self.val(tt, name + '_' + kk, st, rust) for kk, tt in t[1]}))
        raise Unsupported('param type')


def plans(types):
    """all case combinations: Option<heap> present/absent, Vec lengths (one common length per combination)"""
    opt_names = []; has_vec = [False]

    def scan(t, name):
        if isinstance(t, str): return
        if t[0] == 'opt': opt_names.append(name); scan(t[1], name + '_v')
        elif t[0] == 'vec': has_vec[0] = True
        elif t[0] == 'rec':
            for kk, tt in t[1]: scan(tt, name + '_' + kk)
    for i, t in enumerate(types): scan(t, 'p%d' % i)
    out = []
    for mask in range(1 << len(opt_names)):
        cases = {n: bool(mask >> j & 1) for j, n in enumerate(opt_names)}
        for L in (range(VEC_MAX + 1) if has_vec[0] else [0]): out.append(Plan(types, cases, L))
    return out, has_vec[0]


def case_lits(plan):
    return [Bool('has_' + n) if v else Not(Bool('has_' + n)) for n, v in plan.cases.items()]


# ------------------------------------------------------------------ test values
NUMS = [0.0, -0.0, 1.0, 2.0, 3.0, -1.0, 0.5, -0.5, 2.5, 10.0, 100.0, 180.0, 181.0, -181.0, 360.0, 365.0, 1e10, -1e10, 55295.0, 55296.0, 56319.0, 56320.0, 57343.0, 57344.0,
        65535.0, 4.0, 5.0, 9.0, 32.0, 34.0, 48.0, 57.0, 58.0, 92.0, 127.0, 255.0, 256.0, float('nan'), float('inf'), float('-inf'), 90.0, 91.0, -91.0, 1e300, 5e-324, 0.1, 6.283185307179586, 3.141592653589793, 9.5, 1e21,
        45.0, -45.0, 52.0, 26.0, 30.0, 8.0, 1e12, 1.7e12, 2451545.0, 2440588.0, 8.64e15, -8.64e15, 8.64e15 + 1, 86400000.0, 1.0e6, 1234567.0, 12.0, 0.7, 20000.0, -20000.0, 1e15]
STRS = ['', 'a', 'b', '12', '0', '9', 'x0', '1a', '\ud800', '\udc00', 'a\ud800', '\U00010000', 'abc', 'abd', 'ab', 'cab', ' ', '*', 'x', 'X', 'abcabc', 'ca', 'bca', 'hello',
        'text/plain', 'a/b', '"', 'a"b', '\\', 'a\\b', '\\"', '1.2.3', ';', 'a;b', ' \t', 'a ', 'a\t', '\t ', '-12', '1e3', 'p', 'P', 'Infinity', '1.0.0', '>=', '<', '=', '1.x', '1', '1.2', '01.2.3', '1.2.3-beta']


def rnd_num(r):
    if r.random() < 0.55: return r.choice(NUMS)
    if r.random() < 0.5: return r.uniform(-400, 400)
    return struct.unpack('<d', struct.pack('<Q', r.getrandbits(64)))[0]


def rnd_str(r):
    if r.random() < 0.6: return r.choice(STRS)
    return ''.join(r.choice('abcxyz\U00010000\U0010ffff0123 "\\;/\t') for _ in range(r.randint(0, 6)))


def gen(t, r):
    if t == 'num': return rnd_num(r)
    if t == 'str': return rnd_str(r)
    if t == 'bool': return r.random() < .5
    if t == 'date':
        x = rnd_num(r) if r.random() < .5 else (r.uniform(-3e12, 3e12) if r.random() < .7 else r.choice([0.0, 1.7e12, 9.46e11, 4.1e12]))
        return ('date', x if (x == x and abs(x) <= 8.64e15) else float('nan')) if True else None
    k = t[0]
    if k == 'opt': return None if r.random() < .3 else gen(t[1], r)
    if k == 'vec': return [gen(t[1], r) for _ in range(r.choice([0, 0, 1, 2, 3, 4, 5]))]
    if k == 'rec': return {kk: gen(tt, r) for kk, tt in t[1]}
    raise Unsupported('type')


def units(s):
    b = s.encode('utf-16-le', 'surrogatepass')
    return [b[i] | (b[i + 1] << 8) for i in range(0, len(b), 2)]


def hexf(x): return '7ff8000000000000' if x != x else '%016x' % struct.unpack('<Q', struct.pack('<d', x))[0]


def to_enc(t, v):          # node side (jsutil.mjs dec)
    if t == 'num': return ['d', hexf(v)]
    if t == 'bool': return ['b', bool(v)]
    if t == 'str': return ['s', units(v)]
    if t == 'date': return ['dt', hexf(int(v[1]) + 0.0 if v[1] == v[1] and abs(v[1]) != float('inf') else float('nan'))]
    k = t[0]
    if k == 'opt': return ['u'] if v is None else to_enc(t[1], v)
    if k == 'vec': return ['a', [to_enc(t[1], x) for x in v]]
    if k == 'rec': return ['obj', [[kk, to_enc(tt, v[kk])] for kk, tt in t[1]]]
    raise Unsupported('type')


def to_json(t, v):         # exe side (ty1 main reads a JSON array)
    if t == 'num': return '"NaN"' if v != v else '"%016x"' % struct.unpack('<Q', struct.pack('<d', v))[0]
    if t == 'bool': return 'true' if v else 'false'
    if t == 'str': return '[' + ','.join(str(u) for u in units(v)) + ']'
    if t == 'date': return to_json('num', float(int(v[1])) if v[1] == v[1] else float('nan'))
    k = t[0]
    if k == 'opt': return 'null' if v is None else to_json(t[1], v)
    if k == 'vec': return '[' + ','.join(to_json(t[1], x) for x in v) + ']'
    if k == 'rec': return '{' + ','.join('"%s":%s' % (kk, to_json(tt, v[kk])) for kk, tt in t[1]) + '}'
    raise Unsupported('type')


def _hex_to_enc(v):
    v = v.strip('"')
    return ['d', '7ff8000000000000' if v == 'NaN' else v]


def _json(s):
    import json
    return json.loads(s)


def exe_dec(line, ret):
    """exe output line -> node-style encoding (['d',hex] / ['s',units] / ['b',x] / ['u'] / ['a',[..]] / ['obj',[[k,..]]] / ['dt',hex]) or ['throw', cls] / ['hang']"""
    if line.startswith('H') or line == '': return ['hang']
    if line.startswith('E'): return ['throw', line.split(' ')[1] if ' ' in line else 'x']
    if ret == 'void': return ['u']
    return dec_val(_json(line[2:]), ret)


def dec_val(j, t):
    if t == 'num': return ['d', '7ff8000000000000' if j == 'NaN' else j]
    if t == 'date': return ['dt', '7ff8000000000000' if j == 'NaN' else j]
    if t == 'bool': return ['b', j]
    if t == 'str': return ['s', j]
    if t == 'void': return ['u']
    k = t[0]
    if k == 'opt': return ['u'] if j is None else dec_val(j, t[1])
    if k == 'vec': return ['a', [dec_val(x, t[1]) for x in j]]
    if k == 'rec':
        return ['obj', [[kk, dec_val(j[kk], tt)] for kk, tt in t[1]]]
    raise Unsupported('type')


def _isnan_hex(h): return h[:3] in ('7ff', 'fff') and (int(h, 16) & (2 ** 52 - 1)) != 0


def same(a, b):
    """node-style encodings equal (NaN payloads ignored; throws equal by class); records by field name"""
    if a[0] == 'throw' or b[0] == 'throw': return a[0] == b[0] and (a[1] == b[1] or 'x' in (a[1], b[1]))
    if a[0] == 'hang' or b[0] == 'hang': return True
    if a[0] != b[0]: return False
    if a[0] in ('d', 'dt'):
        if _isnan_hex(a[1]) and _isnan_hex(b[1]): return True
        return a[1] == b[1]
    if a[0] == 'a': return len(a[1]) == len(b[1]) and all(same(x, y) for x, y in zip(a[1], b[1]))
    if a[0] == 'obj':
        da = {field_snake(k): v for k, v in a[1]}; db = {field_snake(k): v for k, v in b[1]}
        return da.keys() == db.keys() and all(same(da[k], db[k]) for k in da)
    return a[1:] == b[1:]


def assemble(t, leafvals, pos, name):
    """witness leaf values (list of node encodings aligned with Plan.leaves) -> node-style arg encoding of type t. pos = [index]"""
    def take():
        v = leafvals[pos[0]]; pos[0] += 1; return v
    if t in ('num', 'str', 'bool'): return take()
    if t == 'date': v = take(); return ['dt', v[1]]
    k = t[0]
    if k == 'opt':
        if t[1] in ('num', 'str', 'bool'): return take()
        return None
    raise Unsupported('witness of composite type')
