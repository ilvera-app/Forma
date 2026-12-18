"""Model of the Rust subset the LW1 printer emits (lw1/ts/rust_print.mjs).
Parses the PRINTED Rust text (function bodies) and executes it symbolically with Rust meaning:
f64 = IEEE double (z3 FP), S = Vec<u16> (z3 Seq of 16-bit), helper functions transcribed from the RUNTIME block of the printer
(each one checked against the real compiled Rust by test, see rust_check). Result<T,String>: Ok(x) = return, Err = failure."""
import re, struct
from sem import *
from engine import Engine, Br, St, H, Unsupported, new_state, run_function, snapshot

TOK = re.compile(r"""\s*(?:(?P<lab>'[A-Za-z_]\w*)|(?P<hex>0x[0-9a-fA-F]+u64)|(?P<flt>\d+\.\d+(?:e[+-]?\d+)?)|(?P<int>\d+(?:u16|usize|u32|i32|u64)?)|(?P<id>[A-Za-z_]\w*)|(?P<str>"(?:[^"\\]|\\.)*")|(?P<op>::|->|&&|\|\||==|!=|<=|>=|\.\.=|\.\.|[-+*/%=<>!?&.,;:(){}\[\]]))""")


def tokenize(s):
    pos = 0; out = []
    while pos < len(s):
        m = TOK.match(s, pos)
        if not m or m.end() == pos:
            if s[pos:].strip() == '': break
            raise Unsupported('rust token at ' + s[pos:pos + 30])
        pos = m.end()
        k = m.lastgroup; out.append((k, m.group(k)))
    return out


class P:
    def __init__(self, toks): self.t = toks; self.i = 0
    def peek(self, o=0): return self.t[self.i + o] if self.i + o < len(self.t) else (None, None)
    def nxt(self): x = self.t[self.i]; self.i += 1; return x
    def is_(self, v, o=0): return self.peek(o)[1] == v and self.peek(o)[0] in ('op', 'id', 'lab')
    def eat(self, v):
        if self.is_(v): self.i += 1; return True
        return False
    def need(self, v):
        if not self.eat(v): raise Unsupported('rust parse: expected %s got %s' % (v, self.peek()))

    # ---- items
    def fn_item(self):
        self.need('fn'); name = self.nxt()[1]; self.need('(')
        params = []
        while not self.is_(')'):
            pn = self.nxt()[1]; self.need(':'); ty = self.ty(); params.append((pn, ty))
            if not self.eat(','): break
        self.need(')'); self.need('->'); self.ty()
        body = self.block()
        return name, {'params': [{'pat': ['pvar', p], 'def': None, 'rest': False} for p, _ in params], 'ptypes': [t for _, t in params], 'body': body, 'exprBody': False}

    def ty(self):
        s = ''
        depth = 0
        while True:
            k, v = self.peek()
            if depth == 0 and (v in (',', ')', '{', '=', ';') or v is None): break
            if v == '<': depth += 1
            if v == '>': depth -= 1
            s += v; self.i += 1
            if depth == 0 and v == '>' and self.peek()[1] in (',', ')', '{', '=', ';'): break
        return s

    def block(self):
        self.need('{'); out = []
        while not self.is_('}'): out += self.stmt()
        self.need('}'); return out

    def stmt(self):
        k, v = self.peek()
        if k == 'lab':
            lab = self.nxt()[1][1:]; self.need(':')
            if self.is_('loop'):
                self.nxt(); body = self.block()
                return [['label', lab, ['while', ['bool', True], ['block', body]]]]
            body = self.block(); return [['label', lab, ['block', body]]]
        if v == '{' and k == 'op': return [['block', self.block()]]
        if v == 'let':
            self.nxt(); self.eat('mut'); name = self.nxt()[1]; self.need(':'); self.ty(); self.need('='); e = self.expr(); self.need(';')
            return [['let', ['pvar', name], e]]
        if v == 'if' and k == 'id': return [self.if_()]
        if v == 'return':
            self.nxt(); e = self.expr(); self.need(';')
            if e[0] == 'rok': return [['return', e[1]]]
            if e[0] == 'rerr': return [['throw', ['rerr']]]
            raise Unsupported('rust return of ' + e[0])
        if v == 'break' and k == 'id':
            self.nxt(); lab = None
            if self.peek()[0] == 'lab': lab = self.nxt()[1][1:]
            self.need(';'); return [['break', lab]]
        if v == 'continue' and k == 'id':
            self.nxt(); lab = None
            if self.peek()[0] == 'lab': lab = self.nxt()[1][1:]
            self.need(';'); return [['continue', lab]]
        if v == 'loop' and k == 'id':
            self.nxt(); return [['while', ['bool', True], ['block', self.block()]]]
        # assignment or expression
        e = self.expr()
        if self.eat('='):
            rhs = self.expr(); self.need(';')
            if e[0] != 'var': raise Unsupported('rust assign target')
            return [['expr', ['assign', '=', e, rhs]]]
        if self.is_('}'): return [['return', e]]
        self.need(';'); return [['expr', e]]

    def if_(self):
        self.need('if'); c = self.expr(); then = ['block', self.block()]; els = None
        if self.eat('else'):
            els = self.if_() if self.is_('if') else ['block', self.block()]
        return ['if', c, then, els]

    # ---- expressions (precedence climbing)
    def expr(self): return self.p_or()
    def p_or(self):
        a = self.p_and()
        while self.is_('||'): self.nxt(); a = ['rbin', '||', a, self.p_and()]
        return a
    def p_and(self):
        a = self.p_cmp()
        while self.is_('&&'): self.nxt(); a = ['rbin', '&&', a, self.p_cmp()]
        return a
    def p_cmp(self):
        a = self.p_add()
        while self.peek()[1] in ('==', '!=', '<', '<=', '>', '>=') and self.peek()[0] == 'op':
            op = self.nxt()[1]; a = ['rbin', op, a, self.p_add()]
        return a
    def p_add(self):
        a = self.p_mul()
        while self.peek()[1] in ('+', '-') and self.peek()[0] == 'op':
            op = self.nxt()[1]; a = ['rbin', op, a, self.p_mul()]
        return a
    def p_mul(self):
        a = self.p_cast()
        while self.peek()[1] in ('*', '/', '%') and self.peek()[0] == 'op':
            op = self.nxt()[1]; a = ['rbin', op, a, self.p_cast()]
        return a
    def p_cast(self):
        a = self.p_un()
        while self.is_('as'):
            self.nxt(); ty = self.ty_cast(); a = ['rcast', a, ty]
        return a
    def ty_cast(self):
        s = self.nxt()[1]
        if self.is_('<'):
            depth = 0
            while True:
                v = self.nxt()[1]; s += v
                if v == '<': depth += 1
                if v == '>':
                    depth -= 1
                    if depth == 0: break
        return s
    def p_un(self):
        k, v = self.peek()
        if k == 'op' and v == '!': self.nxt(); return ['run', '!', self.p_un()]
        if k == 'op' and v == '-': self.nxt(); return ['run', '-', self.p_un()]
        if k == 'op' and v == '&': self.nxt(); self.eat('mut'); return self.p_un()
        return self.p_post()
    def p_post(self):
        a = self.p_atom()
        while True:
            if self.is_('.'):
                self.nxt(); name = self.nxt()[1]
                args = []
                if self.is_('('):
                    self.nxt()
                    while not self.is_(')'):
                        args.append(self.expr())
                        if not self.eat(','): break
                    self.need(')')
                a = ['rmeth', a, name, args]
            elif self.is_('?'): self.nxt(); a = ['rtry', a]
            else: return a
    def p_atom(self):
        k, v = self.nxt()
        if k == 'hex': return ['rbits', int(v[:-3], 16)]
        if k == 'flt': return ['rnum', float(v)]
        if k == 'int': return ['rint', int(re.match(r'\d+', v).group())]
        if k == 'str':
            return ['rstrlit', bytes(v[1:-1], 'utf-8').decode('unicode_escape').encode('latin-1').decode('utf-8')]
        if k == 'op' and v == '(':
            e = self.expr(); self.need(')'); return e
        if k == 'id':
            if v == 'true': return ['rbool', True]
            if v == 'false': return ['rbool', False]
            if v == 'None': return ['rnone']
            if v == 'vec' and self.is_('!'):
                self.nxt(); self.need('['); items = []
                while not self.is_(']'):
                    t = self.nxt(); items.append(int(re.match(r'\d+', t[1]).group()))
                    if not self.eat(','): break
                self.need(']'); return ['rvec', items]
            # path
            name = v
            while self.is_('::'): self.nxt(); name += '::' + self.nxt()[1]
            if self.is_('('):
                self.nxt(); args = []
                while not self.is_(')'):
                    args.append(self.expr())
                    if not self.eat(','): break
                self.need(')')
                if name == 'Ok': return ['rok', args[0]]
                if name == 'Err': return ['rerr']
                if name == 'Some': return ['rsome', args[0]]
                return ['rcall', name, args]
            if '::' in name: return ['rpath', name]
            return ['var', name]
        raise Unsupported('rust atom %s' % (v,))


def parse_rust(text):
    """-> {fnname: fn}"""
    i = text.index('\nfn fn_')
    j = text.index('use std::io')
    toks = tokenize(text[i:j])
    p = P(toks); out = {}
    while p.i < len(toks):
        name, fn = p.fn_item(); out[name] = fn
    return out


F = lambda x: x


class RustEngine(Engine):
    def __init__(self, fns, bound=6):
        Engine.__init__(self, [], bound=bound)
        self.fndefs = dict(fns)

    # constants / literals (typed values are JV.num / JV.str / JV.bool so the statement machinery is shared)
    def e_rbits(self, e, st): return self.V(JV.num(fpbits(e[1])), st)
    def e_rnum(self, e, st): return self.V(JV.num(dbl(e[1])), st)
    def e_rint(self, e, st): return self.V(JV.num(dbl(float(e[1]))), st)
    def e_rbool(self, e, st): return self.V(JV.bool(BoolVal(e[1])), st)
    def e_rstrlit(self, e, st): return self.V(JV.str(S(e[1])), st)
    def e_rvec(self, e, st): return self.V(JV.str(seq_lit(e[1])), st)
    def e_rerr(self, e, st): return self.V(JV.undef, st)
    def e_rpath(self, e, st):
        if e[1] == 'std::f64::consts::PI': return self.V(JV.num(fpbits(0x400921FB54442D18)), st)
        raise Unsupported('rust path ' + e[1])
    def e_rok(self, e, st): return self.ev(e[1], st)
    def e_rtry(self, e, st): return self.ev(e[1], st)
    def e_rcast(self, e, st):
        if e[2].startswith('Vec<'): return self.ev(e[1], st)
        raise Unsupported('rust cast ' + e[2])
    def e_rsome(self, e, st): raise Unsupported('Some outside call')
    def e_rnone(self, e, st): raise Unsupported('None outside call')

    def e_run(self, e, st):
        def f(a, s):
            if e[1] == '!': return self.V(JV.bool(Not(JV.b(a))), s)
            return self.V(JV.num(fpNeg(JV.n(a))), s)
        return self.bind(self.ev(e[2], st), f)

    def e_rbin(self, e, st):
        op = e[1]
        if op in ('&&', '||'):
            def f(a, s):
                res = []
                for t, s2 in self.split(JV.b(a), s):
                    if op == '&&': res += self.ev(e[3], s2) if t else self.V(JV.bool(BoolVal(False)), s2)
                    else: res += self.V(JV.bool(BoolVal(True)), s2) if t else self.ev(e[3], s2)
                return res
            return self.bind(self.ev(e[2], st), f)

        def g(a, b, s):
            ta = tag(a)
            if ta == 'num':
                x, y = JV.n(a), JV.n(b)
                if op == '+': return self.V(JV.num(fpAdd(RNE_, x, y)), s)
                if op == '-': return self.V(JV.num(fpSub(RNE_, x, y)), s)
                if op == '*': return self.V(JV.num(fpMul(RNE_, x, y)), s)
                if op == '/': return self.V(JV.num(fpDiv(RNE_, x, y)), s)
                if op == '%': return self.V(JV.num(rust_fmod(x, y)), s)
                m = {'==': fpEQ(x, y), '!=': Not(fpEQ(x, y)), '<': fpLT(x, y), '<=': fpLEQ(x, y), '>': fpGT(x, y), '>=': fpGEQ(x, y)}
                return self.V(JV.bool(m[op]), s)
            if ta == 'str':
                x, y = JV.s(a), JV.s(b)
                if op == '==': return self.V(JV.bool(x == y), s)
                if op == '!=': return self.V(JV.bool(x != y), s)
                if op == '<': return self.V(JV.bool(slt(x, y)), s)
                if op == '>': return self.V(JV.bool(slt(y, x)), s)
                if op == '<=': return self.V(JV.bool(Not(slt(y, x))), s)
                if op == '>=': return self.V(JV.bool(Not(slt(x, y))), s)
            if ta == 'bool':
                if op == '==': return self.V(JV.bool(JV.b(a) == JV.b(b)), s)
                if op == '!=': return self.V(JV.bool(JV.b(a) != JV.b(b)), s)
            raise Unsupported('rust binop %s on %s' % (op, ta))
        return self.bind(self.ev(e[2], st), lambda a, s1: self.bind(self.ev(e[3], s1), lambda b, s2: g(a, b, s2)))

    def e_rmeth(self, e, st):
        name = e[2]

        def f(r, s):
            return self.eval_list(e[3], s, lambda vals, s2: self.rmeth(r, name, vals, s2))
        return self.bind(self.ev(e[1], st), f)

    def rmeth(self, r, name, vals, st):
        t = tag(r)
        if name == 'clone': return self.V(r, st)
        if name == 'is_empty' and t == 'str': return self.V(JV.bool(Length(JV.s(r)) == 0), st)
        if name == 'len' and t == 'str': return self.V(JV.num(int_to_f(Length(JV.s(r)))), st)
        if t == 'num':
            x = JV.n(r)
            m = {'floor': lambda: fpRoundToIntegral(RTN_, x), 'ceil': lambda: fpRoundToIntegral(RTP_, x), 'trunc': lambda: fpRoundToIntegral(RTZ_, x), 'abs': lambda: fpAbs(x), 'sqrt': lambda: fpSqrt(RNE_, x)}
            if name in m: return self.V(JV.num(m[name]()), st)
            if name == 'is_nan': return self.V(JV.bool(fpIsNaN(x)), st)
        raise Unsupported('rust method %s on %s' % (name, t))

    def e_rcall(self, e, st):
        name = e[1]
        if name in self.fndefs:
            return self.eval_list(e[2], st, lambda vals, s: self.call_fn(self.fndefs[name], vals, s, name))
        return self.eval_list(e[2], st, lambda vals, s: self.V(self.rhelper(name, vals), s))

    def rhelper(self, name, vals):
        n = lambda i: JV.n(vals[i]); s_ = lambda i: JV.s(vals[i])
        if name == 'f64::from_bits': raise Unsupported('from_bits non-literal')
        if name == 'f64::abs': return JV.num(fpAbs(n(0)))
        if name == 'f64::floor': return JV.num(fpRoundToIntegral(RTN_, n(0)))
        if name == 'f64::ceil': return JV.num(fpRoundToIntegral(RTP_, n(0)))
        if name == 'f64::trunc': return JV.num(fpRoundToIntegral(RTZ_, n(0)))
        if name == 'f64::sqrt': return JV.num(fpSqrt(RNE_, n(0)))
        if name == 'js_min': return JV.num(r_js_min(n(0), n(1)))
        if name == 'js_max': return JV.num(r_js_max(n(0), n(1)))
        if name == 'js_round': return JV.num(r_js_round(n(0)))
        if name == 'js_sign': return JV.num(r_js_sign(n(0)))
        if name == 's_len': return JV.num(int_to_f(Length(s_(0))))
        if name == 's_code_at': return JV.num(r_s_code_at(s_(0), n(1)))
        if name == 's_char_at': return JV.str(r_s_char_at(s_(0), n(1)))
        if name == 's_cat': return JV.str(Concat(s_(0), s_(1)))
        if name == 's_lit': raise Unsupported('s_lit non-literal')
        if name == 's_index_of': return JV.num(int_to_f(IndexOf(s_(0), s_(1), 0)))
        raise Unsupported('rust call ' + name)

    def e_rcallopt(self, e, st): raise Unsupported('x')

    # calls with Option<f64> arguments: s_slice(&s, a, None|Some(b)), s_substring
    def e_rcall_special(self, e, st): raise Unsupported('x')


# the Rust runtime, transcribed from the printer's RUNTIME block ----------------------------------------------------
def rust_fmod(x, y):
    return fmod(x, y)   # Rust f64 % is C fmod


def r_js_min(a, b):
    return If(Or(fpIsNaN(a), fpIsNaN(b)), NAN, If(And(fpEQ(a, ZERO), fpEQ(b, ZERO)), If(fpIsNegative(a), a, b), If(fpLT(a, b), a, b)))


def r_js_max(a, b):
    return If(Or(fpIsNaN(a), fpIsNaN(b)), NAN, If(And(fpEQ(a, ZERO), fpEQ(b, ZERO)), If(fpIsNegative(a), b, a), If(fpGT(a, b), a, b)))


def r_js_round(x):
    f = fpRoundToIntegral(RTN_, x)
    r = If(fpGEQ(fpSub(RNE_, x, f), dbl(0.5)), fpAdd(RNE_, f, ONE), f)
    r2 = If(And(fpEQ(r, ZERO), fpLT(x, ZERO)), NZERO, r)
    return If(Or(fpIsNaN(x), fpIsInf(x), fpEQ(x, ZERO)), x, If(fpGEQ(fpAbs(x), dbl(4503599627370496.0)), x, r2))


def r_js_sign(x):
    return If(Or(fpIsNaN(x), fpEQ(x, ZERO)), x, If(fpGT(x, ZERO), ONE, NONE))


def r_to_int_or_inf(x):  # x.trunc() + 0.0
    return If(fpIsNaN(x), ZERO, If(fpIsInf(x), x, fpAdd(RNE_, fpRoundToIntegral(RTZ_, x), ZERO)))


def rb_code_at(s, i):      # printed Rust s_code_at, as BV64 index logic: (ok, idx)
    ii = r_to_int_or_inf(i)
    nbs = fpToFP(RNE_, nbv(Length(s)), F64)
    bad = Or(fpLT(ii, ZERO), fpGEQ(ii, nbs))
    return Not(bad), fpToSBV(RTZ_, If(bad, ZERO, ii), BV64)


def rb_rel_idx(x, nb):
    i = r_to_int_or_inf(x); l = fpToFP(RNE_, nb, F64)
    iv = fpToSBV(RTZ_, If(fpIsInf(i), ZERO, i), BV64)
    return If(fpLT(i, ZERO), If(fpLT(fpAdd(RNE_, l, i), ZERO), BitVecVal(0, 64), fpToSBV(RTZ_, If(fpIsInf(i), ZERO, fpAdd(RNE_, l, i)), BV64)),
              If(fpGT(i, l), nb, iv))


def rb_clamp_idx(x, nb):
    i = r_to_int_or_inf(x); l = fpToFP(RNE_, nb, F64)
    iv = fpToSBV(RTZ_, If(fpIsInf(i), ZERO, i), BV64)
    return If(fpLT(i, ZERO), BitVecVal(0, 64), If(fpGT(i, l), nb, iv))


def r_s_code_at(s, i):
    ok, idx = rb_code_at(s, i)
    return If(ok, ubv32_to_f(ZeroExt(16, s[BV2Int(idx, True)])), NAN)


def r_s_char_at(s, i):
    ok, idx = rb_code_at(s, i)
    return If(ok, SubSeq(s, BV2Int(idx, True), 1), Empty(SEQ))


def r_rel_idx(x, n): return BV2Int(rb_rel_idx(x, nbv(n)), True)


def r_clamp_idx(x, n): return BV2Int(rb_clamp_idx(x, nbv(n)), True)


def r_s_slice(s, a, b):  # b: None | f64
    n = Length(s); fr = r_rel_idx(a, n); to = n if b is None else r_rel_idx(b, n)
    return If(fr >= to, Empty(SEQ), SubSeq(s, fr, to - fr))


def r_s_substring(s, a, b):
    n = Length(s); x = r_clamp_idx(a, n); y = n if b is None else r_clamp_idx(b, n)
    lo = If(x > y, y, x); hi = If(x > y, x, y)
    return SubSeq(s, lo, hi - lo)


# Option arguments need the raw AST (Some(x) / None): handle in a subclass override of e_rcall
_orig_e_rcall = RustEngine.e_rcall


def _e_rcall(self, e, st):
    name = e[1]
    if name in ('s_slice', 's_substring'):
        args = e[2]
        last = args[2]
        f = r_s_slice if name == 's_slice' else r_s_substring

        def k(vals, s):
            return self.V(JV.str(f(JV.s(vals[0]), JV.n(vals[1]), None)), s)
        if last[0] == 'rnone':
            return self.eval_list(args[:2], st, k)
        if last[0] == 'rsome':
            return self.eval_list(args[:2] + [last[1]], st, lambda vals, s: self.V(JV.str(f(JV.s(vals[0]), JV.n(vals[1]), JV.n(vals[2]))), s))
        raise Unsupported('Option arg')
    if name == 's_lit':
        return self.V(JV.str(S(e[2][0][1])), st)
    if name == 'f64::from_bits':
        return self.V(JV.num(fpbits(e[2][0][1])), st)
    return _orig_e_rcall(self, e, st)


RustEngine.e_rcall = _e_rcall


def rust_run(text, entry, types, bound=6):
    fns = parse_rust(text)
    eng = RustEngine(fns, bound=bound)
    from equiv import typed_params
    params = typed_params(types)
    st = new_state()
    brs = eng.call_fn(fns[entry], params, st, entry)
    paths = []
    for b in brs:
        if b.k == 'throw': paths.append((b.st.pc, 'throw', ('err', 'Err', None)))
        else: paths.append((b.st.pc, 'ret', snapshot(b.v, b.st)))
    return {'paths': paths, 'cuts': eng.cuts, 'steps': eng.steps}, params



# ---- proven lemmas (lemmas3.py, data/lemmas3.json): when a Rust helper is PROVEN equal to the JS-spec helper for all inputs, the Rust side uses the spec term itself
import json as _json, os as _os
_LEM = {}
try: _LEM = _json.load(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'data', 'lemmas3.json')))
except Exception: pass
ALIASED = []
def _alias(lname, rname, spec):
    if _LEM.get(lname, {}).get('status') == 'proven' and _os.environ.get('NOALIAS') != '1':
        globals()[rname] = spec; ALIASED.append(rname)
_alias('clamp_idx', 'r_clamp_idx', clamp_idx_i)
_alias('rel_idx', 'r_rel_idx', rel_idx_i)
_alias('code_at', 'r_s_code_at', s_code_at)
_alias('code_at', 'r_s_char_at', s_char_at)
_alias('js_round', 'r_js_round', js_round)
