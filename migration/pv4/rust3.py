"""Typed-Rust front end (ty1/t2 printer dialect): parse the printed Rust text and run it symbolically with Rust meaning.
Values: f64 = JV.num (IEEE), S/&[u16]/Vec<u16> = JV.str (Seq of 16-bit), bool = JV.bool, Option<T> = JV.undef (None) | value (Some),
Vec<f64> = heap array. Result: Ok(x) = normal return, Err(JsErr{class,msg}) = throw (class and message compared)."""
import re
from sem import *
import rust2
from rust2 import RustEngine, P as P2, r_js_min, r_js_max, r_js_round, r_s_code_at, r_s_char_at, r_s_slice, r_s_substring, r_to_int_or_inf
import engine
from engine import Engine, Br, St, H, Out, Unsupported, new_state, snapshot, heap_id

TOK3 = re.compile(r"""\s*(?:(?P<lab>'[A-Za-z_]\w*)|(?P<hex>0x[0-9a-fA-F]+u64)|(?P<flt>\d+(?:\.\d+(?:e[+-]?\d+)?|e[+-]?\d+)(?:_f64)?|\d+_f64)|(?P<int>\d+(?:u16|usize|u32|i32|u64)?)|(?P<id>[A-Za-z_]\w*)|(?P<str>"(?:[^"\\]|\\.)*")|(?P<op>::|->|&&|\|\||==|!=|<=|>=|\+=|-=|\*=|/=|\.\.=|\.\.|[-+*/%=<>!?&.,;:(){}\[\]|#]))""")


def tokenize3(s):
    pos = 0; out = []
    while pos < len(s):
        m = TOK3.match(s, pos)
        if not m or m.end() == pos:
            if s[pos:].strip() == '': break
            raise Unsupported('rust token at ' + s[pos:pos + 30].replace('\n', ' '))
        pos = m.end(); k = m.lastgroup; out.append((k, m.group(k)))
    return out


def tail_to_stmts(e):
    """the tail expression of a function body: if/blocks become statements whose tails return (so `return` inside them is allowed)"""
    if e[0] == 'rif':
        def blk(b): return ['block', list(b[1]) + (tail_to_stmts(b[2]) if b[2] is not None else [])]
        els = e[3]
        if els is None: return [['if', e[1], blk(e[2]), None]]
        if els[0] == 'rif': return [['if', e[1], ['block', tail_to_stmts(els)], None]] if False else [['if', e[1], blk(e[2]), ['block', tail_to_stmts(els)]]]
        return [['if', e[1], blk(e[2]), blk(els)]]
    if e[0] == 'rblk': return [['block', list(e[1]) + (tail_to_stmts(e[2]) if e[2] is not None else [])]]
    return [['return_tail', e]]


class P3(P2):
    def item_fn(self):
        self.eat('pub'); self.need('fn'); name = self.nxt()[1]
        if self.is_('<'): raise Unsupported('generic fn')
        self.need('('); params = []
        while not self.is_(')'):
            self.eat('mut'); pn = self.nxt()[1]; self.need(':'); ty = self.ty(); params.append((pn, ty))
            if not self.eat(','): break
        self.need(')'); ret = 'unit'
        if self.eat('->'): ret = self.ty()
        body = self.block()
        return name, {'params': [{'pat': ['pvar', p], 'def': None, 'rest': False} for p, _ in params], 'ptypes': [t for _, t in params], 'ret': ret, 'body': body, 'exprBody': False}

    def ty_cl(self):
        s = ''; depth = 0
        while True:
            k, v = self.peek()
            if depth == 0 and (v in (',', '|', '{', ';', '->') or v is None): break
            if v == '<': depth += 1
            if v == '>': depth -= 1
            s += v; self.i += 1
        return s

    def p_post(self):
        a = self.p_atom()
        while True:
            if self.is_('.'):
                self.nxt(); kk, name = self.nxt()
                if name == 'position' and self.is_('(') and self.peek(1)[1] == '|':      # .position(|x| *x == E).map_or(-1.0, |i| i as f64)  ==  indexOf
                    self.nxt(); self.nxt(); self.nxt(); self.need('|'); self.need('*'); self.nxt(); self.need('=='); e = self.expr(); self.need(')')
                    self.need('.'); self.need('map_or'); self.need('('); m1 = self.expr(); self.need(','); self.need('|'); self.nxt(); self.need('|'); self.nxt(); self.need('as'); self.need('f64'); self.need(')')
                    if m1 != ['run', '-', ['rnum', 1.0]]: raise Unsupported('position default')
                    a = ['rindexof', a, e]
                elif self.is_('('):
                    self.nxt(); args = []
                    while not self.is_(')'):
                        args.append(self.expr())
                        if not self.eat(','): break
                    self.need(')'); a = ['rmeth', a, name, args]
                else: a = ['rfield', a, name]
            elif self.is_('?'): self.nxt(); a = ['rtry', a]
            else: return a

    def ty(self):
        s = ''; depth = 0
        while True:
            k, v = self.peek()
            if depth == 0 and (v in (',', ')', '{', '=', ';') or v is None): break
            if v == '<': depth += 1
            if v == '>': depth -= 1
            s += v; self.i += 1
            if depth == 0 and v == '>' and self.peek()[1] in (',', ')', '{', '=', ';'): break
        return s

    def block_tail(self):
        self.need('{'); out = []; tail = None
        while not self.is_('}'):
            r = self.stmt(allow_tail=True)
            if r and r[0] == 'TAIL': tail = r[1]; break
            out += r
        self.need('}'); return ['rblk', out, tail]

    def block(self):
        b = self.block_tail()
        stmts = list(b[1])
        if b[2] is not None: stmts += tail_to_stmts(b[2])
        return stmts

    def block_unit(self):
        b = self.block_tail()
        stmts = list(b[1])
        if b[2] is not None: stmts.append(['expr', b[2]])
        return stmts

    def stmt(self, allow_tail=False):
        k, v = self.peek()
        if k == 'lab':
            lab = self.nxt()[1][1:]; self.need(':')
            if self.is_('loop'): self.nxt(); return [['label', lab, ['while', ['bool', True], ['block', self.block_unit()]]]]
            if self.is_('while'):
                self.nxt(); c = self.expr(); body = self.block_unit(); return [['label', lab, ['while', ['rwhile_c', c], ['block', body]]]]
            raise Unsupported('labeled item')
        if v == 'while' and k == 'id':
            self.nxt(); c = self.expr(); body = self.block_unit(); return [['while', ['rwhile_c', c], ['block', body]]]
        if v == 'let' and k == 'id':
            self.nxt(); self.eat('mut'); name = self.nxt()[1]
            if self.eat(':'): self.ty()
            if self.eat(';'): return [['let', ['pvar', name], None]]
            self.need('=')
            if self.is_('|'):          # closure without captures: becomes a local function (a capture fails later as an unknown name -> UNKNOWN)
                self.nxt(); params = []
                while not self.is_('|'):
                    self.eat('mut'); pn = self.nxt()[1]; self.need(':'); ty = self.ty_cl(); params.append((pn, ty))
                    if not self.eat(','): break
                self.need('|'); ret = 'unit'
                if self.eat('->'): ret = self.ty_cl()
                body = self.block(); self.need(';')
                uname = '__cl%d_%s' % (len(self.extra), name); self.cl_alias[name] = uname
                self.extra[uname] = {'params': [{'pat': ['pvar', p], 'def': None, 'rest': False} for p, _ in params], 'ptypes': [t for _, t in params], 'ret': ret, 'body': body, 'exprBody': False}
                return []
            e = self.expr(); self.need(';')
            return [['let', ['pvar', name], e]]
        if v == 'for' and k == 'id':
            self.nxt(); var = self.nxt()[1]; self.need('in'); it = self.expr(); body = self.block_unit()
            return [['expr', ['rfor', var, it, ['block', body]]]]
        if v == 'if' and k == 'id':
            e = self.if_expr()
            if self.is_('}') and allow_tail: return ['TAIL', e]
            self.eat(';'); return [['expr', e]]
        if v == 'return' and k == 'id':
            self.nxt()
            if self.is_(';'): self.nxt(); return [['return', None]]
            e = self.expr(); self.need(';'); return [['return', e]]
        if v == '{' and k == 'op':
            b = self.block_tail()
            if self.is_('}') and allow_tail: return ['TAIL', b]
            return [['expr', b]]
        if v in ('break', 'continue') and k == 'id':
            self.nxt(); lab = None
            if self.peek()[0] == 'lab': lab = self.nxt()[1][1:]
            self.need(';'); return [[v, lab]]
        if v == 'loop' and k == 'id':
            self.nxt(); return [['while', ['bool', True], ['block', self.block_unit()]]]
        e = self.expr()
        if self.peek()[1] in ('=', '+=', '-=', '*=', '/=') and self.peek()[0] == 'op':
            op = self.nxt()[1]; rhs = self.expr(); self.need(';')
            if e[0] != 'var': raise Unsupported('rust assign target')
            return [['expr', ['assign', op, e, rhs]]]
        if self.is_('}') and allow_tail: return ['TAIL', e]
        self.need(';'); return [['expr', e]]

    def if_expr(self):
        self.need('if'); c = self.expr(); then = self.block_tail(); els = None
        if self.eat('else'):
            els = self.if_expr() if self.is_('if') else self.block_tail()
        return ['rif', c, then, els]

    def p_atom(self):
        k, v = self.peek()
        if k == 'op' and v == '{': return self.block_tail()
        if k == 'id' and v == 'if': return self.if_expr()
        if k == 'op' and v == '||':          # zero-argument closure `|| expr`: only used as the argument of unwrap_or_else; the pure body is evaluated eagerly
            self.nxt(); return self.expr()
        if k == 'op' and v == '|': raise Unsupported('closure')
        if k == 'id' and v == 'match': raise Unsupported('match')
        if k == 'id' and v == 'JsErr':
            self.nxt(); self.need('{'); self.need('class'); self.need(':'); cls = self.nxt()[1][1:-1]; self.need(',')
            self.need('msg'); self.need(':'); msg = self.expr(); self.eat(','); self.need('}'); return ['rjserr', cls, msg]
        if k == 'id' and v == 'vec' and self.peek(1)[1] == '!':
            self.nxt(); self.nxt(); self.need('[')
            if self.peek()[0] == 'int' and self.peek()[1].endswith('u16'):       # vec![9u16, 10u16]: a string (S)
                units = []
                while not self.is_(']'):
                    units.append(int(re.match(r'\d+', self.nxt()[1]).group()))
                    if not self.eat(','): break
                self.need(']'); return ['rvec', units]
            items = []
            while not self.is_(']'):
                items.append(self.expr())
                if not self.eat(','): break
            self.need(']'); return ['rvecx', items]
        if k == 'op' and v == '[' and self.peek(1)[0] == 'int' and self.peek(1)[1].endswith('u16'):       # &[10u16, 13u16]: a string
            self.nxt(); units = []
            while not self.is_(']'):
                units.append(int(re.match(r'\d+', self.nxt()[1]).group()))
                if not self.eat(','): break
            self.need(']'); return ['rvec', units]
        if k == 'op' and v == '(' and self.peek(1)[1] == ')':
            self.nxt(); self.nxt(); return ['rnone']
        if k == 'op' and v == '(':          # (lo..=hi).contains(&x)
            j = self.i + 1; depth = 1
            while j < len(self.t) and depth:
                if self.t[j][1] == '(' : depth += 1
                elif self.t[j][1] == ')': depth -= 1
                elif self.t[j][1] == '..=' and depth == 1: break
                j += 1
            if j < len(self.t) and self.t[j][1] == '..=' and depth == 1:
                self.nxt(); lo = self.expr(); self.need('..='); hi = self.expr(); self.need(')'); self.need('.'); self.need('contains'); self.need('(')
                self.eat('&'); x = self.expr(); self.need(')')
                return ['rbin', '&&', ['rbin', '<=', lo, x], ['rbin', '<=', x, hi]]
        if k == 'id' and re.fullmatch(r'Rec\d+', v) and self.peek(1)[1] == '{':          # struct literal
            self.nxt(); self.need('{'); fs = []
            while not self.is_('}'):
                fn_ = self.nxt()[1]
                if self.eat(':'): fs.append((fn_, self.expr()))
                else: fs.append((fn_, ['var', fn_]))
                if not self.eat(','): break
            self.need('}'); return ['rstruct', fs]
        if k == 'flt':
            self.nxt(); return ['rnum', float(v.replace('_f64', ''))]
        if k == 'int':
            self.nxt(); return ['rint', int(re.match(r'\d+', v).group())]
        if k == 'id' and v == 'Err':
            self.nxt(); self.need('('); a = self.expr(); self.need(')'); return ['rerrv', a]
        if k == 'id' and v in self.cl_alias and self.peek(1)[1] == '(':
            self.nxt(); self.nxt(); args = []
            while not self.is_(')'):
                args.append(self.expr())
                if not self.eat(','): break
            self.need(')'); return ['rcall', self.cl_alias[v], args]
        return P2.p_atom(self)


def parse3(text):
    a = text.index('use rtlib::*;') + 14
    b = text.index('#[allow(dead_code)] #[derive(Debug, Clone)] enum J')
    toks = tokenize3(text[a:b]); p = P3(toks); fns = {}; consts = {}; first = None; p.extra = fns; p.cl_alias = {}
    while p.i < len(toks):
        k, v = p.peek()
        if v == '#':       # attribute: #[...]
            while not p.is_(']'): p.nxt()
            p.nxt(); continue
        if v == 'struct' or (v == 'pub' and p.peek(1)[1] == 'struct'):
            p.eat('pub'); p.nxt(); p.nxt(); p.need('{')
            while not p.is_('}'): p.nxt()
            p.nxt(); continue
        if v == 'const':
            p.nxt(); name = p.nxt()[1]; p.need(':'); p.ty(); p.need('='); e = p.expr(); p.need(';'); consts[name] = e; continue
        pub = (v == 'pub')
        p.cl_alias = {}
        name, fn = p.item_fn(); fns[name] = fn
        if pub and first is None: first = name
    return fns, consts, first


MATH1 = {'js_sin': 'sin', 'js_cos': 'cos', 'js_tan': 'tan', 'js_asin': 'asin', 'js_acos': 'acos', 'js_atan': 'atan', 'js_exp': 'exp', 'js_log': 'log', 'js_log2': 'log2', 'js_log10': 'log10', 'js_cbrt': 'cbrt'}


def unwrap_or_num(r, d):
    """Option<f64>.unwrap_or(d), pushed through if-then-else trees (table lookups give If(in range, num(c), undef))"""
    s_ = simplify(r)
    if is_app(s_) and s_.decl().kind() == Z3_OP_ITE: return If(s_.arg(0), unwrap_or_num(s_.arg(1), d), unwrap_or_num(s_.arg(2), d))
    tg = tag(s_)
    if tg == 'undef': return d
    if tg == 'num': return JV.n(s_)
    return If(JV.is_undef(s_), d, JV.n(s_))


class Rust3Engine(RustEngine):
    def __init__(self, fns, consts, bound=4):
        RustEngine.__init__(self, fns, bound=bound)
        self.rconsts = consts; self._cc = {}; self.summ = engine.SUMM_RS; self.is_rust = True

    def e_var(self, e, st):
        n = e[1]
        v = self.lookup(n, st)
        if v is not None: return self.V(v, st)
        if n in self.rconsts:
            if n not in self._cc:
                br = self.ev(self.rconsts[n], St([], [{}, {}], {}, st.nid))
                if len(br) != 1 or br[0].k != 'v': raise Unsupported('rust const ' + n)
                self._cc[n] = br[0].v
            return self.V(self._cc[n], st)
        raise Unsupported('rust free name ' + n)

    def e_rstruct(self, e, st):
        names = [n for n, _ in e[1]]
        def k(vals, s): return self.V(s.alloc(H('obj', props=dict(zip(names, vals)))), s)
        return self.eval_list([x for _, x in e[1]], st, k)

    def get_prop(self, v, name, st):
        """field of a (possibly If-of-objects) value: structs are 'obj' (named fields), JsDate is 'date' (field 0 = ms)"""
        hid = heap_id(v)
        if hid is not None and hid in st.heap:
            h = st.heap[hid]
            if h.kind == 'date' and name == '0': return h.props['ms']
            if h.kind == 'obj' and name in h.props: return h.props[name]
            raise Unsupported('field %s of %s' % (name, h.kind))
        s = simplify(v)
        if is_app(s) and s.decl().kind() == Z3_OP_ITE:
            return If(s.arg(0), self.get_prop(s.arg(1), name, st), self.get_prop(s.arg(2), name, st))
        raise Unsupported('field of non-object')

    def e_rindexof(self, e, st):
        def f(a, s):
            def g(x, s2):
                hid = heap_id(a)
                if hid is None or hid not in s2.heap or s2.heap[hid].kind != 'arr': raise Unsupported('position on non-array')
                res = dbl(-1.0)
                for i in range(len(s2.heap[hid].items) - 1, -1, -1):
                    it = s2.heap[hid].items[i]
                    if tag(it) != tag(x) or tag(it) not in ('str', 'num', 'bool'): raise Unsupported('position element type')
                    eq = (JV.s(it) == JV.s(x)) if tag(it) == 'str' else (fpEQ(JV.n(it), JV.n(x)) if tag(it) == 'num' else JV.b(it) == JV.b(x))
                    res = If(eq, dbl(float(i)), res)
                return self.V(JV.num(res), s2)
            return self.bind(self.ev(e[2], s), g)
        return self.bind(self.ev(e[1], st), f)

    def s_rfor(self, s, st):
        # for x in <array>: the array has a concrete length (a Vec parameter is proven per length), so the loop is unrolled exactly
        norm, o = self.lift(self.ev(s[2], st)); outs = list(o); res = []
        for v, s2 in norm:
            hid = heap_id(v)
            if hid is None or hid not in s2.heap or s2.heap[hid].kind != 'arr': raise Unsupported('for over a non-array')
            items = list(s2.heap[hid].items); states = [s2]; s2.scopes.append({})
            for it in items:
                nxt = []
                for a in states:
                    a.scopes[-1][s[1]] = it
                    n, oo = self.ex(s[3], a)
                    for x in oo:
                        if x.k in ('break', 'continue'): raise Unsupported('break/continue in for')
                        x.st.scopes.pop(); outs.append(x)
                    nxt += n
                states = self.merge(nxt) if len(nxt) > 1 else nxt
                if len(states) > self.maxstates: raise Unsupported('too many states in for')
            for a in states: a.scopes.pop()
            res += states
        return res, outs

    def e_rfield(self, e, st):
        return self.bind(self.ev(e[1], st), lambda o, s: self.V(self.get_prop(o, e[2], s), s))

    def e_rwhile_c(self, e, st): return self.ev(e[1], st)
    def e_bool(self, e, st): return self.V(JV.bool(BoolVal(e[1])), st)
    def e__c(self, e, st): return self.V(e[1], st)

    def e_rblk(self, e, st):
        st.scopes.append({})
        norm, outs = self.exl(e[1], [st])
        if outs: raise Unsupported('abrupt exit inside block expression')
        res = []
        for s in norm:
            if e[2] is None: res.append(Br('v', UNDEF, s))
            else: res += self.ev(e[2], s)
        for b in res:
            if len(b.st.scopes) > 1: b.st.scopes.pop()
        return res

    def e_rif(self, e, st):
        def f(c, s):
            res = []
            for t, s2 in self.split(JV.b(c), s):
                if t: res += self.ev(e[2], s2)
                elif e[3] is not None: res += self.ev(e[3], s2)
                else: res.append(Br('v', UNDEF, s2))
            return res
        return self.bind(self.ev(e[1], st), f)

    def s_return_tail(self, s, st): return self.s_return(['return', s[1]], st)

    def s_return(self, s, st):
        if s[1] is None: return [], [Out('ret', UNDEF, st)]
        return Engine.s_return(self, s, st)

    def s_expr(self, s, st):
        e = s[1]
        if e[0] == 'rif':     # statement-level if with abrupt exits inside: run as statements
            return self.s_rif(e, st)
        if e[0] == 'rblk':
            return self.s_rblk_stmt(e, st)
        if e[0] == 'rfor':
            return self.s_rfor(e, st)
        return Engine.s_expr(self, s, st)

    def s_rif(self, e, st):
        norm, o = self.lift(self.ev(e[1], st)); outs = list(o); res = []
        for c, s2 in norm:
            for t, s3 in self.split(JV.b(c), s2):
                br = e[2] if t else e[3]
                if br is None: res.append(s3); continue
                if br[0] == 'rif': n, oo = self.s_rif(br, s3)
                else: n, oo = self.s_rblk_stmt(br, s3)
                res += n; outs += oo
        return res, outs

    def s_rblk_stmt(self, b, st):
        stmts = list(b[1])
        if b[2] is not None: stmts.append(['expr', b[2]])
        st.scopes.append({})
        n, o = self.exl(stmts, [st])
        for x in n: x.scopes.pop()
        for x in o: x.st.scopes.pop()
        return n, o

    def e_rerrv(self, e, st):
        return self.bind(self.ev(e[1], st), lambda v, s: [Br('throw', v, s)])

    def e_rjserr(self, e, st):
        def f(m, s):
            v = s.alloc(H('err', cls=e[1], props={'message': m}))
            return [Br('v', v, s)]
        return self.bind(self.ev(e[2], st), f)

    def e_rok(self, e, st): return self.ev(e[1], st)
    def e_rnone(self, e, st): return self.V(UNDEF, st)
    def e_rsome(self, e, st): return self.ev(e[1], st)
    def e_rtry(self, e, st): return self.ev(e[1], st)

    def e_rvecx(self, e, st):
        def k(vals, s):
            if not vals or all(tag(v) in ('num', 'str', 'bool') for v in vals):
                return self.V(s.alloc(H('arr', items=list(vals))), s)
            raise Unsupported('vec of non-f64 expression')
        return self.eval_list(e[1], st, k)

    def e_rvec(self, e, st): return self.V(JV.str(seq_lit(e[1])), st)

    def e_rcast(self, e, st):
        if e[2] in ('Vec<u16>', 'f64', 'usize', 'u16', 'i32', 'u32'): return self.ev(e[1], st)
        raise Unsupported('rust cast ' + e[2])

    def e_rpath(self, e, st):
        n = e[1]
        if n == 'f64::NAN': return self.V(JV.num(NAN), st)
        if n == 'f64::INFINITY': return self.V(JV.num(PINF), st)
        if n == 'f64::NEG_INFINITY': return self.V(JV.num(NINF), st)
        if n == 'std::f64::consts::PI': return self.V(JV.num(fpbits(0x400921FB54442D18)), st)
        if n == 'JsDate::now': return self.V(st.alloc(H('date', props={'ms': JV.num(engine.NOW_MS)})), st)
        if n == 'std::f64::consts::E': return self.V(JV.num(fpbits(0x4005BF0A8B145769)), st)
        raise Unsupported('rust path ' + n)

    def e_rbin(self, e, st):
        op = e[1]
        if op in ('&&', '||'): return RustEngine.e_rbin(self, e, st)

        def g(a, b, s):
            ta, tb = tag(a), tag(b)
            if op in ('==', '!=') and not (ta == 'num' and tb == 'num'):
                if ta == 'num' or tb == 'num': raise Unsupported('Option<f64> equality')
                eq = (JV.b(a) == JV.b(b)) if (ta == 'bool' and tb == 'bool') else (a == b)
                return self.V(JV.bool(eq if op == '==' else Not(eq)), s)
            return RustEngine.e_rbin(self, ['rbin', op, ['_c', a], ['_c', b]], s)
        return self.bind(self.ev(e[2], st), lambda a, s1: self.bind(self.ev(e[3], s1), lambda b, s2: g(a, b, s2)))

    def e_assign(self, e, st):
        op = e[1]
        if op == '=': return Engine.e_assign(self, e, st)
        rop = {'+=': '+', '-=': '-', '*=': '*', '/=': '/'}[op]
        return Engine.e_assign(self, ['assign', '=', e[2], ['rbin', rop, e[2], e[3]]], st)

    def rmeth(self, r, name, vals, st):
        t = tag(r)
        if name in ('clone', 'to_vec', 'to_owned', 'as_slice'): return self.V(r, st)
        hid = heap_id(r)
        if hid is not None and hid in st.heap and st.heap[hid].kind == 'arr':
            h = st.heap[hid]
            if name == 'len': return self.V(JV.num(dbl(float(len(h.items)))), st)
            if name == 'push': h.items.append(vals[0]); return self.V(UNDEF, st)
            if name == 'is_empty': return self.V(JV.bool(BoolVal(not h.items)), st)
            if name in ('to_vec', 'clone'): return self.V(st.alloc(H('arr', items=list(h.items))), st)
        if name in ('iter', 'cloned') and not vals: return self.V(r, st)
        if name in ('unwrap_or', 'unwrap_or_else'):
            if tag(r) is None and tag(vals[0]) == 'num': return self.V(JV.num(unwrap_or_num(r, JV.n(vals[0]))), st)    # Option<f64>: a number or None (assumption in the proof: params are undef or num)
            if tag(r) is None and tag(vals[0]) == 'str': return self.V(JV.str(If(JV.is_undef(r), JV.s(vals[0]), JV.s(r))), st)
            return self.V(If(JV.is_undef(r), vals[0], r), st)
        if name == 'is_some': return self.V(JV.bool(Not(JV.is_undef(r))), st)
        if name == 'is_none': return self.V(JV.bool(JV.is_undef(r)), st)
        return RustEngine.rmeth(self, r, name, vals, st)

    def rhelper(self, name, vals):
        n = lambda i: JV.n(vals[i]); s_ = lambda i: JV.s(vals[i])
        if name == 'truthy_num': return JV.bool(Not(Or(fpEQ(n(0), ZERO), fpIsNaN(n(0)))))
        if name == 'truthy_s': return JV.bool(Length(s_(0)) != 0)
        for js, op in (('js_band', 'band'), ('js_bor', 'bor'), ('js_bxor', 'bxor'), ('js_shl', 'shl'), ('js_shr', 'shr'), ('js_ushr', 'ushr')):
            if name == js: return self.binop(op, vals[0], vals[1])
        if name == 'js_num_to_str': return JV.str(num_to_str(n(0)))
        if name == 's_index': return self._str_idx_val(s_(0), n(1))
        if name == 's_starts_with': return JV.bool(PrefixOf(s_(1), s_(0)))
        if name == 's_ends_with': return JV.bool(SuffixOf(s_(1), s_(0)))
        if name == 'js_is_int': return JV.bool(is_int(n(0)))
        if name in MATH1: return JV.num(uf('math_' + MATH1[name], F64, F64)(n(0)))
        if name in ('js_atan2', 'js_pow'): return JV.num(uf('math_' + name[3:], F64, F64, F64)(n(0), n(1)))
        if name == 'js_is_nan': return JV.bool(fpIsNaN(n(0)))
        return RustEngine.rhelper(self, name, vals)


def is_value_like(x):
    s = simplify(x)
    return is_app(s) and s.decl().kind() == Z3_OP_DT_CONSTRUCTOR and all(is_fp_value(simplify(c)) or is_const_seq(simplify(c)) or is_true(simplify(c)) or is_false(simplify(c)) for c in s.children())


def is_const_seq(c):
    return const_str(c) is not None


def _rcall3(self, e, st):
    name = e[1]
    if name == 'v_index':
        def k(vals, s):
            h = s.heap[heap_id(vals[0])]
            return self.V(self.arr_index(h, vals[1]) if tag(vals[1]) == 'num' else UNDEF, s)
        return self.eval_list(e[2], st, k)
    if name in ('s_slice', 's_substring'):
        args = e[2]; last = args[2]; f = r_s_slice if name == 's_slice' else r_s_substring
        if last[0] == 'rnone': return self.eval_list(args[:2], st, lambda vals, s: self.V(JV.str(f(JV.s(vals[0]), JV.n(vals[1]), None)), s))
        if last[0] == 'rsome': return self.eval_list(args[:2] + [last[1]], st, lambda vals, s: self.V(JV.str(f(JV.s(vals[0]), JV.n(vals[1]), JV.n(vals[2]))), s))
        raise Unsupported('Option arg')
    if name == 's_lit': return self.V(JV.str(S(e[2][0][1])), st)
    if name == 're_test':
        a0 = e[2][0]
        if a0[0] != 'rcall' or a0[1] != 're_lit' or a0[2][1][0] != 'rstrlit': raise Unsupported('regex shape')
        s0 = a0[2][0]
        if s0[0] == 'rvec': src = ''.join(chr(x) for x in s0[1])
        elif s0[0] == 'rcall' and s0[1] == 's_lit' and s0[2][0][0] == 'rstrlit': src = s0[2][0][1]
        else: raise Unsupported('regex shape')
        fl = a0[2][1][1]
        if any(c in fl for c in 'gy'): raise Unsupported('regex flags')
        return self.eval_list(e[2][1:], st, lambda vals, s: self.V(JV.bool(uf('rx_%s_%s' % (src, fl), SEQ, BoolSort())(to_str(to_prim(vals[0])))), s))
    if name == 'f64::from_bits': return self.V(JV.num(fpbits(e[2][0][1])), st)
    if name == 's_join':
        def kj(vals, s):
            hid = heap_id(vals[0])
            if hid is None or hid not in s.heap or s.heap[hid].kind != 'arr': raise Unsupported('s_join of non-array')
            parts = []
            for i, it in enumerate(s.heap[hid].items):
                if tag(it) != 'str': raise Unsupported('s_join element')
                if i: parts.append(JV.s(vals[1]))
                parts.append(JV.s(it))
            return self.V(JV.str(Concat(*parts) if len(parts) > 1 else (parts[0] if parts else Empty(SEQ))), s)
        return self.eval_list(e[2], st, kj)
    if name == 'JsDate::new': return self.eval_list(e[2], st, lambda vals, s: self.V(s.alloc(H('date', props={'ms': JV.num(timeclip(JV.n(vals[0])))})), s))
    if name == 'Vec::new' and not e[2]: return self.V(st.alloc(H('arr', items=[])), st)
    if name in self.fndefs and not self.fndefs[name]['params'] and name.startswith('c_'):
        # constant table / constant function (printed `c_name()`): evaluated once, a fresh copy of the array per call
        zc = self.__dict__.setdefault('_zc', {})
        if name in zc: return self.V(st.alloc(H('arr', items=list(zc[name]))), st) if zc[name] is not None and not isinstance(zc[name], tuple) else self.V(zc[name][1], st)
        brs = self.call_fn(self.fndefs[name], [], st, name)
        if len(brs) == 1 and brs[0].k == 'v':
            v = brs[0].v; hid = heap_id(v)
            if hid is not None and hid in brs[0].st.heap and brs[0].st.heap[hid].kind == 'arr' and all(tag(x) in ('num', 'str', 'bool') and is_value_like(x) for x in brs[0].st.heap[hid].items):
                zc[name] = list(brs[0].st.heap[hid].items)
            elif hid is None and tag(v) in ('num', 'str', 'bool') and is_value_like(v): zc[name] = ('v', v)
        return brs
    if name in self.fndefs:
        return self.eval_list(e[2], st, lambda vals, s: self.call_fn(self.fndefs[name], vals, s, name))
    return self.eval_list(e[2], st, lambda vals, s: self.V(self.rhelper(name, vals), s))


Rust3Engine.e_rcall = _rcall3


def rust3_run(text, params, bound=4, parsed=None, build=None):
    fns, consts, first = parsed if parsed else parse3(text)
    eng = Rust3Engine(fns, consts, bound=bound)
    st = new_state()
    if build is not None: params = build(st)
    brs = eng.call_fn(fns[first], params, st, first)
    paths = []
    for b in brs:
        if b.k == 'throw': paths.append((b.st.pc, 'throw', snapshot(b.v, b.st)))
        else: paths.append((b.st.pc, 'ret', snapshot(b.v, b.st)))
    return {'paths': paths, 'cuts': eng.cuts, 'steps': eng.steps}, first, fns[first]
