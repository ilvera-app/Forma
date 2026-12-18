"""PV4 translation validation of straight-line FP code (Rust runtime port vs the C++ reference from V8 13.6).
Both sources are parsed with tree-sitter and run symbolically on z3 FP / bit-vectors. No forking: every statement runs under an activation
condition `act`; assignments are guarded (x := If(act, new, old)); returns are collected as (guard, value) pairs. Branches that are infeasible
under the domain assumption are skipped (solver check): this is also how code that is outside the domain (loops of the huge-argument reduction) is excluded.
Semantics: IEEE double RNE, u32/i32/u64/i64 wrap-around, shifts as in C/Rust, f64->int casts saturating (NaN->0) on both sides."""
import re, sys, os, hashlib
from z3 import *
from tree_sitter import Language, Parser
import tree_sitter_rust, tree_sitter_cpp

F64 = Float64(); RNE_ = RNE()
class Unsup(Exception): pass
class _Unset: pass
UNSET = _Unset()
W = {'i32': 32, 'u32': 32, 'i64': 64, 'u64': 64, 'i16': 16, 'u16': 16, 'i8': 8, 'u8': 8, 'usize': 64, 'isize': 64}
SIGNED = {'i32', 'i64', 'i16', 'i8', 'isize'}
CT = {'double': 'f64', 'int': 'i32', 'int32_t': 'i32', 'uint32_t': 'u32', 'u_int32_t': 'u32', 'int64_t': 'i64', 'uint64_t': 'u64', 'unsigned': 'u32', 'long': 'i64',
      'f64': 'f64', 'i32': 'i32', 'u32': 'u32', 'i64': 'i64', 'u64': 'u64', 'usize': 'u64', 'bool': 'bool', 'u16': 'u16', 'i16': 'i16', 'u8': 'u8', 'i8': 'i8'}
BITS_DECLS = {}; BITS_EXPR = {}


def bits_var(x):
    nm = 'bits_' + hashlib.md5(x.sexpr().encode()).hexdigest()[:12]
    b = BitVec(nm, 64)
    if nm not in BITS_DECLS:
        BITS_EXPR[nm] = (b, x)
        BITS_DECLS[nm] = Or(And(fpIsNaN(x), b == BitVecVal(0x7ff8000000000000, 64)), And(Not(fpIsNaN(x)), fpBVToFP(b, F64) == x))
    return b


class V:
    __slots__ = ('t', 'e')
    def __init__(self, t, e): self.t = t; self.e = e
    def __repr__(self): return 'V(%s,%s)' % (self.t, str(self.e)[:60])


TRUE = BoolVal(True); FALSE = BoolVal(False)
def band(a, b):
    if is_true(a): return b
    if is_true(b): return a
    if is_false(a) or is_false(b): return FALSE
    return And(a, b)
def bor(a, b):
    if is_false(a): return b
    if is_false(b): return a
    if is_true(a) or is_true(b): return TRUE
    return Or(a, b)
def bnot(a):
    if is_true(a): return FALSE
    if is_false(a): return TRUE
    return Not(a)
def fconst(x): return FPVal(x, F64)
def lit(n): return V('lit', n)
def tobits(v, w): return BitVecVal(v % (1 << w), w)


def to_t(v, t):
    """convert value v to type t (explicit cast semantics)."""
    if v.t == t: return v
    if v.t == 'lit':
        if t == 'f64': return V('f64', fconst(float(v.e)))
        if t == 'bool': return V('bool', BoolVal(v.e != 0))
        return V(t, tobits(int(v.e), W[t]))
    if t == 'f64':
        if v.t in SIGNED: return V(t, fpSignedToFP(RNE_, v.e, F64))
        if v.t in W: return V(t, fpUnsignedToFP(RNE_, v.e, F64))
        if v.t == 'bool': return V(t, If(v.e, fconst(1.0), fconst(0.0)))
    if v.t == 'f64' and t in W:
        w = W[t]; x = v.e
        if t in SIGNED:
            mx = BitVecVal((1 << (w - 1)) - 1, w); mn = BitVecVal(-(1 << (w - 1)), w)
            hi_ = fconst(float(2 ** (w - 1))); lo_ = fconst(float(-(2 ** (w - 1)) - 1))
            r = If(fpIsNaN(x), BitVecVal(0, w), If(fpGEQ(x, hi_), mx, If(fpLEQ(x, lo_), mn, fpToSBV(RTZ(), x, BitVecSort(w)))))
        else:
            mx = BitVecVal((1 << w) - 1, w)
            r = If(fpIsNaN(x), BitVecVal(0, w), If(fpGEQ(x, fconst(float(2 ** w))), mx, If(fpLEQ(x, fconst(-1.0)), BitVecVal(0, w), fpToUBV(RTZ(), x, BitVecSort(w)))))
        return V(t, r)
    if v.t in W and t in W:
        a, b = W[v.t], W[t]
        if a == b: return V(t, v.e)
        if a > b: return V(t, Extract(b - 1, 0, v.e))
        return V(t, SignExt(b - a, v.e) if v.t in SIGNED else ZeroExt(b - a, v.e))
    if v.t == 'bool' and t in W: return V(t, If(v.e, tobits(1, W[t]), tobits(0, W[t])))
    if t == 'bool': return V('bool', truthy(v))
    raise Unsup('cast %s -> %s' % (v.t, t))


def truthy(v):
    if v.t == 'bool': return v.e
    if v.t == 'lit': return BoolVal(v.e != 0)
    if v.t == 'f64': return Not(fpEQ(v.e, fconst(0.0)))
    return v.e != BitVecVal(0, W[v.t])


def rank(a, b):
    if a == 'f64' or b == 'f64': return 'f64'
    if a == b: return a
    if a == 'lit': return b
    if b == 'lit': return a
    if a == 'bool': return b
    if b == 'bool': return a
    wa, wb = W[a], W[b]
    if wa != wb: return a if wa > wb else b
    return a if a not in SIGNED else b      # same width: unsigned wins


def binop(op, a, b):
    if op in ('<<', '>>'):
        if a.t == 'lit' and b.t == 'lit': return lit(a.e << b.e if op == '<<' else a.e >> b.e)
        t = a.t if a.t != 'lit' else 'i32'
        x = to_t(a, t).e; s = to_t(b, t).e
        if op == '<<': return V(t, x << s)
        return V(t, (x >> s) if t in SIGNED else LShR(x, s))
    t = rank(a.t, b.t)
    if t == 'lit':
        x, y = a.e, b.e
        f = {'+': lambda: x + y, '-': lambda: x - y, '*': lambda: x * y, '&': lambda: x & y, '|': lambda: x | y, '^': lambda: x ^ y}
        if op in f: return lit(f[op]())
        if op == '/': return lit(int(x / y))
        cmp = {'<': x < y, '<=': x <= y, '>': x > y, '>=': x >= y, '==': x == y, '!=': x != y}
        if op in cmp: return V('bool', BoolVal(cmp[op]))
        raise Unsup('lit op ' + op)
    if t == 'bool':
        x, y = a.e if a.t == 'bool' else truthy(a), b.e if b.t == 'bool' else truthy(b)
        if op == '==': return V('bool', x == y)
        if op == '!=': return V('bool', x != y)
        raise Unsup('bool op ' + op)
    x, y = to_t(a, t).e, to_t(b, t).e
    if t == 'f64':
        f = {'+': lambda: fpAdd(RNE_, x, y), '-': lambda: fpSub(RNE_, x, y), '*': lambda: fpMul(RNE_, x, y), '/': lambda: fpDiv(RNE_, x, y)}
        if op in f: return V('f64', f[op]())
        c = {'<': fpLT, '<=': fpLEQ, '>': fpGT, '>=': fpGEQ, '==': fpEQ}
        if op in c: return V('bool', c[op](x, y))
        if op == '!=': return V('bool', Not(fpEQ(x, y)))
        raise Unsup('f64 op ' + op)
    sg = t in SIGNED
    f = {'+': lambda: x + y, '-': lambda: x - y, '*': lambda: x * y, '&': lambda: x & y, '|': lambda: x | y, '^': lambda: x ^ y,
         '/': lambda: (x / y) if sg else UDiv(x, y), '%': lambda: SRem(x, y) if sg else URem(x, y)}
    if op in f: return V(t, f[op]())
    c = {'<': (lambda: x < y) if sg else (lambda: ULT(x, y)), '<=': (lambda: x <= y) if sg else (lambda: ULE(x, y)), '>': (lambda: x > y) if sg else (lambda: UGT(x, y)),
         '>=': (lambda: x >= y) if sg else (lambda: UGE(x, y)), '==': lambda: x == y, '!=': lambda: x != y}
    if op in c: return V('bool', c[op]())
    raise Unsup('int op ' + op)


def vite(c, a, b):
    """value-level If (a when c, else b)"""
    if a is None: return b
    if b is None: return a
    if a is UNSET: return b
    if b is UNSET: return a
    if is_true(c): return a
    if is_false(c): return b
    if isinstance(a, tuple):
        if isinstance(b, tuple) and len(a) == len(b): return tuple(vite(c, x, y) for x, y in zip(a, b))
        raise Unsup('tuple merge')
    if isinstance(a, dict):
        if not isinstance(b, dict): raise Unsup('opt merge')
        return {'opt': True, 'some': If(c, a['some'], b['some']), 'val': vite(c, a['val'], b['val'])}
    if isinstance(a, list): raise Unsup('array merge')
    t = a.t if a.t == b.t else rank(a.t, b.t)
    if t == 'lit': return V('lit', None) if False else V('i32', If(c, to_t(a, 'i32').e, to_t(b, 'i32').e))
    return V(t, If(c, to_t(a, t).e, to_t(b, t).e))


def zero_like(v):
    if isinstance(v, tuple): return tuple(zero_like(x) for x in v)
    if isinstance(v, dict): return {'opt': True, 'some': FALSE, 'val': zero_like(v['val'])}
    if v.t == 'f64': return V('f64', fconst(0.0))
    if v.t == 'bool': return V('bool', FALSE)
    if v.t == 'lit': return V('i32', tobits(0, 32))
    return V(v.t, tobits(0, W[v.t]))


def veq(a, b):
    if isinstance(a, tuple): return And(*[veq(x, y) for x, y in zip(a, b)])
    if isinstance(a, dict): return And(a['some'] == b['some'], Implies(a['some'], veq(a['val'], b['val'])))
    if a is None or b is None: return TRUE
    t = a.t if a.t != 'lit' else b.t
    if t == 'lit': t = 'i32'
    x, y = to_t(a, t).e, to_t(b, t).e
    if t == 'f64': return Or(And(fpIsNaN(x), fpIsNaN(y)), x == y)    # NaN payload not observable in JS; +0 / -0 are distinct (SMT '=' on FP)
    return x == y


class Interp:
    def __init__(self, lang, src, assume=()):
        self.lang = lang
        self.parser = Parser(Language(tree_sitter_rust.language() if lang == 'rust' else tree_sitter_cpp.language()))
        self.src = src if isinstance(src, bytes) else src.encode()
        self.tree = self.parser.parse(self.src)
        if self.tree.root_node.has_error: raise Unsup('parse error in %s source' % lang)
        self.funcs = {}; self.globals = {}; self.assume = list(assume)
        self.solver = Solver(); self.solver.set('timeout', int(os.environ.get('TV_FEAS_MS', '1500')))
        for a in self.assume: self.solver.add(a)
        self.added = set(); self._feas = {}; self.scopes = []; self.rets = []; self.act = TRUE; self.nfeas = 0
        self.collect(self.tree.root_node)

    def T(self, n): return self.src[n.start_byte:n.end_byte].decode()

    # ---------------------------------------------------------------- declarations
    def collect(self, n):
        for c in n.children:
            if c.type in ('function_item', 'function_definition'):
                nm = self.T(c.child_by_field_name('name')) if self.lang == 'rust' else self.T(self.fdecl(c).child_by_field_name('declarator'))
                self.funcs[nm] = c
            elif c.type == 'const_item':
                self.globals[self.T(c.child_by_field_name('name'))] = ('lazy_rust', c)
            elif c.type in ('mod_item', 'declaration_list', 'namespace_definition'):
                self.collect(c)
            elif c.type == 'declaration' and self.lang == 'cpp':
                self.scopes = [{}]; self.act = TRUE
                self.decl_c(c); self.globals.update({k: v for k, v in self.scopes[0].items() if not k.startswith('__ty_')}); self.scopes = []

    def fdecl(self, c):
        d = c.child_by_field_name('declarator')
        while d.type != 'function_declarator': d = d.child_by_field_name('declarator')
        return d

    def lookup(self, nm):
        for s in reversed(self.scopes):
            if nm in s: return s
        if nm in self.globals:
            g = self.globals[nm]
            if isinstance(g, tuple) and g and g[0] == 'lazy_rust':
                c = g[1]; saved = (self.scopes, self.act); self.scopes = [{}]; self.act = TRUE
                v = self.ev(c.child_by_field_name('value')); ty = c.child_by_field_name('type')
                if ty.type == 'primitive_type': v = to_t(v, CT[self.T(ty)])
                elif ty.type == 'array_type':
                    et = CT[self.T(ty.child_by_field_name('element'))]; v = [to_t(x, et) for x in v]
                self.scopes, self.act = saved; self.globals[nm] = v
            return self.globals
        raise Unsup('unknown name ' + nm)

    # ---------------------------------------------------------------- calls
    def bind_params(self, fn, args, cast):
        if self.lang == 'rust':
            pl = [p for p in fn.child_by_field_name('parameters').children if p.type == 'parameter']
            for p, a in zip(pl, args):
                ty = p.child_by_field_name('type')
                if cast and ty.type == 'primitive_type' and isinstance(a, V): a = to_t(a, CT[self.T(ty)])
                self.scopes[-1][self.T(p.child_by_field_name('pattern')).replace('mut ', '').strip()] = a
        else:
            pl = [p for p in self.fdecl(fn).child_by_field_name('parameters').children if p.type == 'parameter_declaration']
            for p, a in zip(pl, args):
                d = p.child_by_field_name('declarator'); tn = CT.get(self.T(p.child_by_field_name('type')))
                ptr = d.type == 'pointer_declarator'
                while d.type == 'pointer_declarator': d = d.child_by_field_name('declarator')
                if cast and not ptr and isinstance(a, V) and tn: a = to_t(a, tn)
                self.scopes[-1][self.T(d)] = a

    def ret_type(self, fn):
        rt = fn.child_by_field_name('return_type') if self.lang == 'rust' else fn.child_by_field_name('type')
        if rt is not None and rt.type in ('primitive_type', 'type_identifier'): return CT.get(self.T(rt))
        return None

    def run(self, fn, args):
        self.scopes = [{}]; self.rets = []
        self.bind_params(fn, args, True)
        v = self.ev(fn.child_by_field_name('body'))
        if self.lang == 'rust' and v is not None and not is_false(self.act): self.rets.append((self.act, v)); self.act = FALSE
        return self.rets

    def call(self, nm, args):
        fn = self.funcs.get(nm)
        if fn is None: raise Unsup('call to unknown function ' + nm)
        saved = (self.scopes, self.rets, self.act)
        rets = self.run(fn, args); self.scopes, self.rets, self.act = saved
        if not rets: return None
        rtn = self.ret_type(fn)
        outs = [(g, to_t(v, rtn) if (rtn and isinstance(v, V)) else v) for g, v in rets]
        out = outs[-1][1]
        for g, x in reversed(outs[:-1]): out = vite(g, x, out)
        return out

    def run_paths(self, nm, args):
        """top level: list of (guard, value); guards are mutually exclusive and cover every input that satisfies the assumptions"""
        fn = self.funcs[nm]; self.act = TRUE
        rets = self.run(fn, args); rtn = self.ret_type(fn)
        return [(g, to_t(v, rtn) if (rtn and isinstance(v, V)) else v) for g, v in rets]

    # ---------------------------------------------------------------- feasibility (domain assumption)
    def feasible(self, c):
        c = simplify(c)
        if is_true(c): return True
        if is_false(c): return False
        k = c.get_id(); hit = self._feas.get(k)
        if hit is not None and hit[0].eq(c): return hit[1]
        self.solver.push(); self.solver.add(c); r = self.solver.check(); self.solver.pop(); self.nfeas += 1
        res = r != unsat; self._feas[k] = (c, res); return res

    # ---------------------------------------------------------------- evaluation
    def ev(self, n):
        m = getattr(self, 'n_' + n.type, None)
        if m is None: raise Unsup('node type %s: %s' % (n.type, self.T(n)[:70]))
        return m(n)

    def named(self, n): return [c for c in n.children if c.is_named and c.type not in ('comment', 'line_comment', 'block_comment', 'doc_comment', 'preproc_call', 'preproc_directive', 'preproc_if', 'preproc_def')]

    def n_block(self, n): return self.block(self.named(n))
    def n_compound_statement(self, n): return self.block(self.named(n))
    def block(self, kids):
        self.scopes.append({}); val = None
        for i, c in enumerate(kids):
            if is_false(self.act): break
            v = self.ev(c)
            if i == len(kids) - 1 and (c.type != 'expression_statement' or not self.T(c).rstrip().endswith(';')) and c.type not in ('let_declaration', 'declaration', 'const_item'): val = v
        self.scopes.pop(); return val
    def n_expression_statement(self, n):
        v = None
        for c in self.named(n): v = self.ev(c)
        return v
    def n_parenthesized_expression(self, n): return self.ev(self.named(n)[0])
    def n_condition_clause(self, n): return self.ev(n.child_by_field_name('value'))
    def n_identifier(self, n):
        nm = self.T(n)
        if nm == 'None' and self.lang == 'rust': return {'opt': True, 'some': FALSE, 'val': UNSET}
        s = self.lookup(nm); return s[nm]
    def n_number_literal(self, n):
        t = self.T(n).replace("'", '').lower()
        if re.fullmatch(r'0x[0-9a-f]+u?l*', t): return lit(int(re.sub(r'[ul]+$', '', t), 16))
        if re.fullmatch(r'\d+u?l*', t): return lit(int(re.sub(r'[ul]+$', '', t)))
        return V('f64', fconst(float(t.rstrip('f'))))
    def n_integer_literal(self, n):
        t = self.T(n).replace('_', '').lower()
        m = re.fullmatch(r'(0x[0-9a-f]+|\d+)(u8|u16|u32|u64|usize|i8|i16|i32|i64|isize)?', t)
        if not m: raise Unsup('int lit ' + t)
        v = int(m.group(1), 16) if m.group(1).startswith('0x') else int(m.group(1))
        return to_t(lit(v), CT[m.group(2)]) if m.group(2) else lit(v)
    def n_float_literal(self, n):
        t = re.sub(r'f64$', '', self.T(n).replace('_', '').lower()); return V('f64', fconst(float(t)))
    def n_boolean_literal(self, n): return V('bool', BoolVal(self.T(n) == 'true'))
    def n_true(self, n): return V('bool', TRUE)
    def n_false(self, n): return V('bool', FALSE)
    def n_unary_expression(self, n):
        op = self.T(n.children[0]); v = self.ev(n.children[1])
        if isinstance(v, (list, dict, tuple)): raise Unsup('unary on aggregate')
        if op == '-':
            if v.t == 'lit': return lit(-v.e)
            if v.t == 'f64': return V('f64', fpNeg(v.e))
            return V(v.t, -v.e)
        if op == '!':
            if v.t == 'bool': return V('bool', Not(v.e))
            if self.lang == 'cpp': return V('bool', Not(truthy(v)))
            return V(v.t, ~v.e)
        if op == '~': return V(v.t, ~v.e) if v.t != 'lit' else lit(~v.e)
        if op == '+': return v
        raise Unsup('unary ' + op)
    def n_binary_expression(self, n):
        op = self.T(n.child_by_field_name('operator'))
        if op in ('&&', '||'):
            ta = truthy(self.ev(n.child_by_field_name('left')))
            old = self.act; self.act = band(old, ta if op == '&&' else bnot(ta))
            tb = truthy(self.ev(n.child_by_field_name('right'))); self.act = old
            return V('bool', And(ta, tb) if op == '&&' else Or(ta, tb))
        return binop(op, self.ev(n.child_by_field_name('left')), self.ev(n.child_by_field_name('right')))
    def n_type_cast_expression(self, n): return to_t(self.ev(n.child_by_field_name('value')), CT[self.T(n.child_by_field_name('type'))])
    def n_cast_expression(self, n): return to_t(self.ev(n.child_by_field_name('value')), CT[self.T(n.child_by_field_name('type'))])
    def n_conditional_expression(self, n):
        c = truthy(self.ev(n.child_by_field_name('condition')))
        return self.branch(c, lambda: self.ev(n.child_by_field_name('consequence')), lambda: self.ev(n.child_by_field_name('alternative')))
    def branch(self, c, f1, f2):
        """if/else: the true side runs under act&c, the false side under act&!c. After it the activation is the union of the sides that did not return."""
        a0 = self.act; a1 = band(a0, c); a2 = band(a0, bnot(c))
        v1 = v2 = None; al1 = al2 = FALSE
        if self.feasible(a1): self.act = a1; v1 = f1(); al1 = self.act
        if self.feasible(a2):
            self.act = a2
            if f2: v2 = f2()
            al2 = self.act
        self.act = bor(al1, al2)
        if v1 is not None and v2 is not None: return vite(c, v1, v2)
        return v1 if v1 is not None else v2
    def n_if_expression(self, n):
        c = truthy(self.ev(n.child_by_field_name('condition'))); alt = n.child_by_field_name('alternative')
        f2 = (lambda: self.ev(self.named(alt)[0])) if alt is not None else None
        return self.branch(c, lambda: self.ev(n.child_by_field_name('consequence')), f2)
    def n_if_statement(self, n):
        c = truthy(self.ev(n.child_by_field_name('condition'))); alt = n.child_by_field_name('alternative')
        f2 = (lambda: self.ev(self.named(alt)[0])) if alt is not None else None
        self.branch(c, lambda: self.ev(n.child_by_field_name('consequence')), f2); return None
    def n_switch_statement(self, n):
        v = self.ev(self.named(n.child_by_field_name('condition'))[0]) if n.child_by_field_name('condition').type == 'condition_clause' else self.ev(n.child_by_field_name('condition'))
        a0 = self.act; rest = TRUE; alive = FALSE
        for cs in [c for c in self.named(n.child_by_field_name('body')) if c.type == 'case_statement']:
            val = cs.child_by_field_name('value'); stmts = [c for c in self.named(cs) if val is None or c.id != val.id]
            cond = TRUE if val is None else binop('==', v, self.ev(val)).e
            ca = band(rest, cond); self.act = band(a0, ca)
            if self.feasible(self.act):
                for s in stmts:
                    if is_false(self.act): break
                    self.ev(s)
                alive = bor(alive, self.act)
            rest = band(rest, bnot(cond))
        self.act = bor(alive, band(a0, rest)) if False else alive
        return None
    def n_pointer_expression(self, n):
        m = re.fullmatch(r'\*const_cast<[^>]*>\(&(\w+)\[(\d+)\]\)', self.T(n).strip())
        if not m: raise Unsup('pointer expr ' + self.T(n)[:60])
        s = self.lookup(m.group(1)); return s[m.group(1)][int(m.group(2))]
    def n_else_clause(self, n): return self.ev(self.named(n)[0])
    def n_return_statement(self, n):
        kids = self.named(n); v = self.ev(kids[0]) if kids else None
        self.rets.append((self.act, v)); self.act = FALSE; return None
    def n_return_expression(self, n): return self.n_return_statement(n)
    def n_match_expression(self, n):
        v = self.ev(n.child_by_field_name('value')); arms = [a for a in n.child_by_field_name('body').children if a.type == 'match_arm']
        a0 = self.act; res = None; alive = FALSE; rest = TRUE
        for arm in arms:
            binds = {}; cond = self.pat_cond(arm.child_by_field_name('pattern'), v, binds)
            ca = band(rest, cond); self.act = band(a0, ca)
            if self.feasible(self.act):
                self.scopes.append(binds); r = self.ev(arm.child_by_field_name('value')); self.scopes.pop()
                alive = bor(alive, self.act)
                if r is not None: res = r if res is None else vite(ca, r, res)
            rest = band(rest, bnot(cond))
        self.act = alive
        return res
    def pat_cond(self, pat, v, binds):
        kids = self.named(pat)
        if pat.type == 'match_pattern':
            return TRUE if not kids else self.pat_cond(kids[0], v, binds)
        if pat.type == 'integer_literal': return binop('==', v, self.n_integer_literal(pat)).e
        if pat.type == 'tuple_struct_pattern':
            if self.T(pat.child_by_field_name('type')) == 'Some' and isinstance(v, dict):
                self.bind_pat(kids[1], v['val'], binds); return v['some']
        if pat.type == 'identifier' and self.T(pat) == 'None' and isinstance(v, dict): return Not(v['some'])
        if self.T(pat).strip() == '_': return TRUE
        raise Unsup('pattern ' + self.T(pat))
    def bind_pat(self, p, v, binds):
        if p.type == 'identifier': binds[self.T(p)] = v; return
        if p.type == 'mut_pattern': return self.bind_pat([c for c in self.named(p) if c.type != 'mutable_specifier'][0], v, binds)
        if p.type == 'tuple_pattern':
            for q, x in zip(self.named(p), v): self.bind_pat(q, x, binds)
            return
        raise Unsup('bind pattern ' + p.type)
    def n_tuple_expression(self, n): return tuple(self.ev(c) for c in self.named(n))
    def n_array_expression(self, n): return [self.ev(c) for c in self.named(n)]
    def n_initializer_list(self, n): return [self.ev(c) for c in self.named(n)]
    def n_scoped_identifier(self, n):
        t = self.T(n)
        if t == 'f64::NAN': return V('f64', fpNaN(F64))
        if t == 'f64::INFINITY': return V('f64', fpPlusInfinity(F64))
        if t == 'f64::NEG_INFINITY': return V('f64', fpMinusInfinity(F64))
        raise Unsup('path ' + t)
    def n_let_declaration(self, n):
        pat = n.child_by_field_name('pattern'); val = n.child_by_field_name('value'); ty = n.child_by_field_name('type')
        v = self.ev(val) if val is not None else None
        if v is not None and ty is not None and ty.type == 'primitive_type' and isinstance(v, V): v = to_t(v, CT[self.T(ty)])
        self.let_bind(pat, v); return None
    def let_bind(self, p, v):
        if p.type == 'identifier': self.scopes[-1][self.T(p)] = v if v is not None else UNSET; return
        if p.type == 'mut_pattern': return self.let_bind([c for c in self.named(p) if c.type != 'mutable_specifier'][0], v)
        if p.type == 'tuple_pattern':
            for i, q in enumerate(self.named(p)): self.let_bind(q, v[i] if v is not None else None)
            return
        raise Unsup('let pattern ' + p.type)
    def n_const_item(self, n):
        nm = self.T(n.child_by_field_name('name')); v = self.ev(n.child_by_field_name('value')); ty = n.child_by_field_name('type')
        if ty.type == 'primitive_type': v = to_t(v, CT[self.T(ty)])
        elif ty.type == 'array_type': et = CT[self.T(ty.child_by_field_name('element'))]; v = [to_t(x, et) for x in v]
        self.scopes[-1][nm] = v; return None
    def n_assignment_expression(self, n):
        l = n.child_by_field_name('left'); rv = self.ev(n.child_by_field_name('right')); op = '='
        for c in n.children:
            if not c.is_named: op = self.T(c)
        if op != '=': rv = binop(op[:-1], self.ev(l), rv)
        self.assign(l, rv); return rv
    def n_compound_assignment_expr(self, n):
        l = n.child_by_field_name('left'); op = self.T(n.child_by_field_name('operator'))
        rv = binop(op[:-1], self.ev(l), self.ev(n.child_by_field_name('right'))); self.assign(l, rv); return None
    def assign(self, l, rv):
        if l.type == 'identifier':
            nm = self.T(l); sc = self.lookup(nm); old = sc[nm]
            if old is UNSET: sc[nm] = rv if is_true(self.act) else vite(self.act, rv, zero_like(rv)); return
            if isinstance(old, V) and isinstance(rv, V) and old.t != 'lit' and rv.t != old.t: rv = to_t(rv, old.t)
            sc[nm] = vite(self.act, rv, old); return
        if l.type in ('subscript_expression', 'index_expression'):
            arr, idx = self.arr_idx(l)
            if idx.t != 'lit': raise Unsup('symbolic index store')
            old = arr[idx.e]
            if isinstance(old, V) and isinstance(rv, V) and old.t != 'lit' and old.t != rv.t: rv = to_t(rv, old.t)
            arr[idx.e] = vite(self.act, rv, old); return
        if l.type == 'parenthesized_expression': return self.assign(self.named(l)[0], rv)
        raise Unsup('assign to ' + l.type)
    def arr_idx(self, n):
        if n.type == 'subscript_expression':
            return self.ev(n.child_by_field_name('argument')), self.ev(self.named(n.child_by_field_name('indices'))[0])
        k = self.named(n); return self.ev(k[0]), self.ev(k[1])
    def n_subscript_expression(self, n): return self.index(*self.arr_idx(n))
    def n_index_expression(self, n): return self.index(*self.arr_idx(n))
    def index(self, arr, idx):
        if idx.t == 'lit': return arr[idx.e]
        i = to_t(idx, 'i64').e if idx.t != 'u64' else idx.e
        res = arr[-1]
        for k in range(len(arr) - 2, -1, -1): res = vite(i == tobits(k, 64), arr[k], res)
        return res
    def n_declaration(self, n): self.decl_c(n); return None
    def decl_c(self, n):
        tyn = n.child_by_field_name('type'); t = CT.get(self.T(tyn))
        for d in n.children_by_field_name('declarator'):
            val = None; arrsz = None
            if d.type == 'init_declarator': val = d.child_by_field_name('value'); d = d.child_by_field_name('declarator')
            if d.type == 'array_declarator':
                sz = d.child_by_field_name('size'); arrsz = int(self.T(sz), 0) if sz is not None else None; d = d.child_by_field_name('declarator')
            nm = self.T(d)
            if t is None: raise Unsup('type ' + self.T(tyn))
            if arrsz is not None or (val is not None and val.type == 'initializer_list'):
                items = self.ev(val) if val is not None else []
                items = [to_t(x, t) for x in items]
                if arrsz is not None and len(items) < arrsz: items += [to_t(lit(0), t) for _ in range(arrsz - len(items))]
                self.scopes[-1][nm] = items
            else:
                self.scopes[-1][nm] = to_t(self.ev(val), t) if val is not None else to_t(lit(0), t)
    def n_call_expression(self, n):
        fn = n.child_by_field_name('function'); argn = self.named(n.child_by_field_name('arguments'))
        if self.lang == 'cpp':
            if fn.type == 'template_function':
                nm = self.T(fn.child_by_field_name('name'))
                if nm == 'static_cast':
                    ty = self.named(fn.child_by_field_name('arguments'))[0]
                    return to_t(self.ev(argn[0]), CT[self.T(ty.child_by_field_name('type'))])
                if nm == 'NegateWithWraparound':
                    ty = CT[self.T(self.named(fn.child_by_field_name('arguments'))[0].child_by_field_name('type'))]
                    v = to_t(self.ev(argn[0]), ty); return V(ty, -v.e)
                raise Unsup('template call ' + nm)
            nm = self.T(fn)
            if 'numeric_limits<double>' in nm:
                if 'NaN' in nm: return V('f64', fpNaN(F64))
                if 'infinity' in nm: return V('f64', fpPlusInfinity(F64))
            if nm in ('GET_HIGH_WORD', 'GET_LOW_WORD', 'EXTRACT_WORDS', 'INSERT_WORDS', 'SET_HIGH_WORD', 'SET_LOW_WORD'): return self.c_macro(nm, argn)
            if nm in ('SubWithWraparound', 'AddWithWraparound', 'MulWithWraparound'):
                a, b = self.ev(argn[0]), self.ev(argn[1]); return binop({'SubWithWraparound': '-', 'AddWithWraparound': '+', 'MulWithWraparound': '*'}[nm], a, b)
            if nm in ('fabs', 'std::fabs'): return V('f64', fpAbs(to_t(self.ev(argn[0]), 'f64').e))
            if nm in ('sqrt', 'std::sqrt'): return V('f64', fpSqrt(RNE_, to_t(self.ev(argn[0]), 'f64').e))
            return self.call(nm, [self.ev(a) for a in argn])
        if fn.type == 'field_expression':
            return self.rust_method(self.ev(fn.child_by_field_name('value')), self.T(fn.child_by_field_name('field')), [self.ev(a) for a in argn])
        nm = self.T(fn); args = [self.ev(a) for a in argn]
        if nm == 'Some': return {'opt': True, 'some': TRUE, 'val': args[0]}
        if nm == 'f64::from_bits': return V('f64', fpBVToFP(simplify(to_t(args[0], 'u64').e), F64))
        return self.call(nm, args)
    def rust_method(self, r, m, args):
        if m == 'abs' and r.t == 'f64': return V('f64', fpAbs(r.e))
        if m == 'to_bits': return V('u64', self.bits(r.e))
        if m == 'sqrt': return V('f64', fpSqrt(RNE_, r.e))
        if m == 'floor': return V('f64', fpRoundToIntegral(RTN(), r.e))
        if m == 'trunc': return V('f64', fpRoundToIntegral(RTZ(), r.e))
        if m == 'is_nan': return V('bool', fpIsNaN(r.e))
        if m == 'is_infinite': return V('bool', fpIsInf(r.e))
        if m == 'is_finite': return V('bool', And(Not(fpIsNaN(r.e)), Not(fpIsInf(r.e))))
        raise Unsup('method ' + m)
    def bits(self, x):
        """bit pattern of a double as a BV64: a variable b determined by x through fpBVToFP (cvc5-compatible, no fp.to_ieee_bv); same name on both sides for the same x"""
        b = bits_var(x)
        nm = b.decl().name()
        if nm not in self.added: self.added.add(nm); self.assume.append(BITS_DECLS[nm])
        return b
    def c_macro(self, nm, a):
        def hiw(d): return Extract(63, 32, self.bits(to_t(self.ev(d), 'f64').e))
        def low(d): return Extract(31, 0, self.bits(to_t(self.ev(d), 'f64').e))
        if nm == 'GET_HIGH_WORD': self.assign(a[0], V('u32', hiw(a[1])))
        elif nm == 'GET_LOW_WORD': self.assign(a[0], V('u32', low(a[1])))
        elif nm == 'EXTRACT_WORDS': self.assign(a[0], V('u32', hiw(a[2]))); self.assign(a[1], V('u32', low(a[2])))
        elif nm == 'INSERT_WORDS':
            self.assign(a[0], V('f64', fpBVToFP(simplify(Concat(to_t(self.ev(a[1]), 'u32').e, to_t(self.ev(a[2]), 'u32').e)), F64)))
        elif nm == 'SET_HIGH_WORD': self.assign(a[0], V('f64', fpBVToFP(simplify(Concat(to_t(self.ev(a[1]), 'u32').e, low(a[0]))), F64)))
        elif nm == 'SET_LOW_WORD': self.assign(a[0], V('f64', fpBVToFP(simplify(Concat(hiw(a[0]), to_t(self.ev(a[1]), 'u32').e)), F64)))
        return None
