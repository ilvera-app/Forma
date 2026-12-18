t = open('rust3.py', encoding='utf-8').read()


def rep(old, new):
    global t
    assert old in t, old[:60]
    t = t.replace(old, new, 1)


rep("""        if v == 'let' and k == 'id':
            self.nxt(); self.eat('mut'); name = self.nxt()[1]
            if self.eat(':'): self.ty()
            if self.eat(';'): return [['let', ['pvar', name], None]]
            self.need('=');""", """        if v == 'let' and k == 'id':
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
""")
rep("""    def p_post(self):
        a = self.p_atom()""", """    def ty_cl(self):
        s = ''; depth = 0
        while True:
            k, v = self.peek()
            if depth == 0 and (v in (',', '|', '{', ';', '->') or v is None): break
            if v == '<': depth += 1
            if v == '>': depth -= 1
            s += v; self.i += 1
        return s

    def p_post(self):
        a = self.p_atom()""")
rep("""                if self.is_('('):
                    self.nxt(); args = []
                    while not self.is_(')'):
                        args.append(self.expr())
                        if not self.eat(','): break
                    self.need(')'); a = ['rmeth', a, name, args]
                else: a = ['rfield', a, name]""", """                if name == 'position' and self.is_('(') and self.peek(1)[1] == '|':      # .position(|x| *x == E).map_or(-1.0, |i| i as f64)  ==  indexOf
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
                else: a = ['rfield', a, name]""")
rep("""        if v == 'if' and k == 'id':
            e = self.if_expr()
            if self.is_('}') and allow_tail: return ['TAIL', e]""", """        if v == 'for' and k == 'id':
            self.nxt(); var = self.nxt()[1]; self.need('in'); it = self.expr(); body = self.block_unit()
            return [['expr', ['rfor', var, it, ['block', body]]]]
        if v == 'if' and k == 'id':
            e = self.if_expr()
            if self.is_('}') and allow_tail: return ['TAIL', e]""")
rep("""        if k == 'op' and v == '(':          # (lo..=hi).contains(&x)""", """        if k == 'op' and v == '(' and self.peek(1)[1] == ')':
            self.nxt(); self.nxt(); return ['rnone']
        if k == 'op' and v == '(':          # (lo..=hi).contains(&x)""")
rep("""    toks = tokenize3(text[a:b]); p = P3(toks); fns = {}; consts = {}; first = None""", """    toks = tokenize3(text[a:b]); p = P3(toks); fns = {}; consts = {}; first = None; p.extra = fns; p.cl_alias = {}""")
rep("""        name, fn = p.item_fn(); fns[name] = fn""", """        p.cl_alias = {}
        name, fn = p.item_fn(); fns[name] = fn""")
rep("""            self.nxt(); self.need('('); a = self.expr(); self.need(')'); return ['rerrv', a]
        return P2.p_atom(self)""", """            self.nxt(); self.need('('); a = self.expr(); self.need(')'); return ['rerrv', a]
        if k == 'id' and v in self.cl_alias and self.peek(1)[1] == '(':
            self.nxt(); self.nxt(); args = []
            while not self.is_(')'):
                args.append(self.expr())
                if not self.eat(','): break
            self.need(')'); return ['rcall', self.cl_alias[v], args]
        return P2.p_atom(self)""")
rep("""    def e_rfield(self, e, st):""", """    def e_rindexof(self, e, st):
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

    def e_rfield(self, e, st):""")
rep("""        if name in ('unwrap_or', 'unwrap_or_else'):""", """        if name in ('iter', 'cloned') and not vals: return self.V(r, st)
        if name in ('unwrap_or', 'unwrap_or_else'):""")
open('rust3.py', 'w', encoding='utf-8').write(t)
