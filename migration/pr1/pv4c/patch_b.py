e = open('engine.py', encoding='utf-8').read()


def rep(old, new):
    global e
    assert old in e, old[:70]
    e = e.replace(old, new, 1)


rep("LOCAL0 = 1_000_000", '''SUMM_JS = {}     # compositional proofs: callee name -> summary spec (the callee is PROVEN equal on both sides; callers use one uninterpreted function for it)
SUMM_RS = {}
SUMM_USED = []


def shape_of(sn):
    """snapshot -> shape (prim kinds only), None when not summarisable"""
    if sn[0] == 'prim':
        t = tag(sn[1])
        return ('prim', t) if t in ('num', 'str', 'bool') else None
    if sn[0] == 'arr':
        xs = [shape_of(x) for x in sn[1]]
        return None if any(x is None for x in xs) else ('arr', xs)
    if sn[0] == 'obj':
        xs = [(k, shape_of(x)) for k, x in sn[1]]
        return None if any(x is None for _, x in xs) else ('obj', xs)
    if sn[0] == 'date': return ('date',)
    return None


def summary_value(spec, vals, st, rust):
    """result of a summarised call: the callee's result shape with every leaf an uninterpreted function of the arguments"""
    kinds = spec['args']; base = spec['uf']
    raw = []
    for k, v in zip(kinds, vals):
        if tag(v) != k: return None
        raw.append(JV.n(v) if k == 'num' else JV.s(v) if k == 'str' else JV.b(v))
    asorts = [x.sort() for x in raw]
    cnt = [0]

    def build(sh):
        if sh[0] == 'prim':
            cnt[0] += 1; rs = {'num': F64, 'str': SEQ, 'bool': BoolSort()}[sh[1]]
            r = uf('%s_%d' % (base, cnt[0]), *asorts, rs)(*raw) if raw else uf('%s_%d' % (base, cnt[0]), rs)()
            return JV.num(r) if sh[1] == 'num' else JV.str(r) if sh[1] == 'str' else JV.bool(r)
        if sh[0] == 'arr': return st.alloc(H('arr', items=[build(x) for x in sh[1]]))
        if sh[0] == 'obj': return st.alloc(H('obj', props={(field_snake(k) if rust else k): build(x) for k, x in sh[1]}))
        if sh[0] == 'date':
            cnt[0] += 1
            r = uf('%s_%d' % (base, cnt[0]), *asorts, F64)(*raw)
            return st.alloc(H('date', props={'ms': JV.num(timeclip(r))}))
    return build(spec['shape'])


LOCAL0 = 1_000_000''')
rep("""    def call_fn(self, fn, vals, st, name=None):
        d = self._depth""", """    def call_fn(self, fn, vals, st, name=None):
        spec = getattr(self, 'summ', {}).get(name)
        if spec is not None and len(vals) == len(spec['args']) and name != getattr(self, 'entry_name', None):
            v = summary_value(spec, vals, st, getattr(self, 'is_rust', False))
            if v is not None:
                if name not in SUMM_USED: SUMM_USED.append(name)
                return [Br('v', v, st)]
        d = self._depth""")
rep("""    def __init__(self, prog, bound=6, maxstates=64, depth=5, lang='js'):""", """    summ = SUMM_JS

    def __init__(self, prog, bound=6, maxstates=64, depth=5, lang='js'):""")
open('engine.py', 'w', encoding='utf-8').write(e)

t = open('rust3.py', encoding='utf-8').read()
old = """        RustEngine.__init__(self, fns, bound=bound)
        self.rconsts = consts; self._cc = {}"""
assert old in t
t = t.replace(old, """        RustEngine.__init__(self, fns, bound=bound)
        self.rconsts = consts; self._cc = {}; self.summ = engine.SUMM_RS; self.is_rust = True""", 1)
open('rust3.py', 'w', encoding='utf-8').write(t)
