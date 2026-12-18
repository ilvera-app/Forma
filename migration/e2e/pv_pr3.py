"""PR3 Rust-side models (installed by e2e/pv_t4helpers.py). Each one is listed in pr3/TRUST_ADD.md with its check.
B2a  re_replace(&re_lit(SRC, FLAGS), s, rep)  ==  the SAME unknown function rx_replace(SRC, FLAGS, s, rep) the JS side uses for
     s.replace(/SRC/FLAGS, rep) and s.replaceAll(/SRC/FLAGS, rep). ASSUMED equal (rtlib regex engine == V8 for that pattern);
     checked per pattern exhaustive-bounded vs node (pr3/tools/check_re_replace.mjs). Only literal regexes; anything else -> UNKNOWN."""
from z3 import SeqSort, BitVecSort


def _lit_units(a):
    """AST of a literal string argument -> python str (UTF-16 units as chars), or None"""
    if a[0] == 'rvec': return ''.join(chr(x) for x in a[1])
    if a[0] == 'rref' and len(a) > 1: return _lit_units(a[1])
    if a[0] == 'rcall' and a[1] == 's_lit' and a[2][0][0] == 'rstrlit': return a[2][0][1]
    if a[0] == 'rstrlit': return a[1]
    return None


def install():
    import rust3
    from sem import JV, uf, SEQ, sv, to_str, to_prim
    from engine import Unsupported
    E = rust3.Rust3Engine
    if getattr(E, '_pr3', False): return
    old = E.e_rcall

    def e_rcall(self, e, st):
        name = e[1]
        if name == 're_replace':
            a0 = e[2][0]
            while a0[0] in ('rref',) and len(a0) > 1: a0 = a0[1]
            if a0[0] != 'rcall' or a0[1] != 're_lit' or len(a0[2]) != 2 or a0[2][1][0] != 'rstrlit': raise Unsupported('re_replace regex shape')
            src = _lit_units(a0[2][0]); fl = a0[2][1][1]
            if src is None: raise Unsupported('re_replace regex source')
            f = uf('rx_replace', SEQ, SEQ, SEQ, SEQ, SEQ)
            return self.eval_list(e[2][1:], st, lambda vals, s: self.V(JV.str(f(JV.s(sv(src)), JV.s(sv(fl)), JV.s(vals[0]), JV.s(vals[1]))), s))
        return old(self, e, st)
    E.e_rcall = e_rcall
    E._pr3 = True
    install_b3()
    install_b4()
    install_import()
    install_b6()
    install_b8()
    install_match()
    install_retest()
    install_reconst()


# ---------------------------------------------------------------------------------------------------------------- B3
# B3a  decodeURIComponent / encodeURIComponent (JS) and uri_decode_component / uri_encode_component (Rust, Result) are the SAME
#      pair of unknown functions on both sides: ok(s) says "no URIError", val(s) is the result text. ASSUMED equal (rtlib == V8);
#      checked exhaustive-bounded vs node (pr3/tools/rechk/check_uri.mjs). The error message is not modelled (class URIError only).
# B3b  Rust try pattern printed by t4:  let T = || -> Result<..> { BODY };  if let Ok(V) = T() { return V; }  REST
#      is read as the JS statement  try { BODY } catch { REST }  (BODY's Ok(x) = return x, Err/? = throw). Only this exact shape.
# B3c  return type Nul<T> (T or JS null): the Rust None of the result is the JS null (the judge's own encoding). Return type only.
def install_b3():
    import re as _re
    import engine, rust3, types3
    from sem import JV, uf, SEQ, BoolSort, to_str, to_prim, NULL, UNDEF
    from engine import Unsupported, Br, H
    if getattr(engine, '_pr3b3', False): return
    URI = {'decodeURIComponent': 'dec', 'encodeURIComponent': 'enc', 'uri_decode_component': 'dec', 'uri_encode_component': 'enc'}

    def uri(self, which, s, st):
        ok = uf('uri_%s_ok' % which, SEQ, BoolSort())(s)
        out = []
        for t, s2 in self.split(ok, st):
            if t: out.append(Br('v', JV.str(uf('uri_%s' % which, SEQ, SEQ)(s)), s2))
            else: out.append(Br('throw', s2.alloc(H('err', cls='URIError', props={})), s2))
        return out
    E = engine.Engine
    old_call = E.e_call

    def e_call(self, e, st):
        c = e[1]
        if c[0] == 'var' and c[1] in ('decodeURIComponent', 'encodeURIComponent') and not self.is_local(c[1], st) and c[1] not in self.fndefs and len(e[2]) == 1:
            return self.eval_list(e[2], st, lambda vals, s: uri(self, URI[c[1]], to_str(to_prim(vals[0])), s))
        return old_call(self, e, st)
    E.e_call = e_call
    R = rust3.Rust3Engine
    old_r = R.e_rcall

    def e_rcall(self, e, st):
        if e[1] in ('uri_decode_component', 'uri_encode_component') and e[1] not in self.fndefs and len(e[2]) == 1:
            return self.eval_list(e[2], st, lambda vals, s: uri(self, URI[e[1]], JV.s(vals[0]), s))
        return old_r(self, e, st)
    R.e_rcall = e_rcall
    # ---- B3b parser
    P = rust3.P3
    old_stmt = P.stmt

    def stmt(self, allow_tail=False):
        k, v = self.peek()
        if v == 'let' and k == 'id' and self.peek(2)[1] == '=' and self.peek(3)[1] == '||' and self.peek(4)[1] == '->':
            name = self.peek(1)[1]; save = self.i
            self.i += 5; self.ty_cl()
            body = self.block(); self.need(';')
            pat = [('id', 'if'), ('id', 'let'), ('id', 'Ok'), ('op', '(')]
            if [self.peek(j) for j in range(4)] != pat: self.i = save; raise Unsupported('closure use (not the try pattern)')
            self.i += 4; vname = self.nxt()[1]
            want = [(')',), ('=',), (name,), ('(',), (')',), ('{',), ('return',), (vname,), (';',), ('}',)]
            for w in want:
                if self.nxt()[1] != w[0]: self.i = save; raise Unsupported('closure use (not the try pattern)')
            return [['pr3_try', body]]
        return old_stmt(self, allow_tail)
    P.stmt = stmt
    old_item = P.item_fn

    def item_fn(self):
        name, f = old_item(self)
        b = f['body']
        for i, s in enumerate(b):
            if s and s[0] == 'pr3_try':
                f['body'] = b[:i] + [['try', s[1], None, b[i + 1:]]]
                break
        if 'pr3_try' in repr(f['body']): raise Unsupported('try pattern not at function top level')
        return name, f
    P.item_fn = item_fn
    # ---- B3c Nul<T> return
    old_parse = types3.parse_type

    def parse_type(s):
        m = _re.fullmatch(r'\s*Nul<(num|str|bool)>\s*', s)
        if m: rust3._PR3_NUL_RET = True; return ('nul', m.group(1))
        return old_parse(s)
    types3.parse_type = parse_type
    old_rs = types3.ret_supported
    types3.ret_supported = lambda t: True if (isinstance(t, tuple) and t[0] == 'nul') else old_rs(t)
    old_sup = types3.supported
    types3.supported = lambda t: False if (isinstance(t, tuple) and t[0] == 'nul') else old_sup(t)
    old_dec = types3.dec_val
    types3.dec_val = lambda j, t: (['nl'] if j is None else old_dec(j, t[1])) if (isinstance(t, tuple) and t[0] == 'nul') else old_dec(j, t)
    old_run = rust3.rust3_run

    def rust3_run(text, params, bound=4, parsed=None, build=None, **kw):
        r = old_run(text, params, bound=bound, parsed=parsed, build=build, **kw)
        if getattr(rust3, '_PR3_NUL_RET', False):
            out = []
            for p in r[0]['paths']:
                pc, kind, sn = p
                if kind == 'ret' and sn[0] == 'prim' and sn[1].eq(UNDEF): sn = ('prim', NULL)
                out.append((pc, kind, sn))
            r[0]['paths'] = out
        return r
    rust3.rust3_run = rust3_run
    engine._pr3b3 = True


# ---------------------------------------------------------------------------------------------------------------- B4
# B4  s.replace(/SRC/FLAGS, F) with F a top-level function of the file (JS), and
#     re_replace_fn(&re_lit(SRC, FLAGS), s, &mut |_a0: S| -> Result<S, JsErr> { f(&_a0) }) (Rust)
#     = the SAME unknown functions rxfn_ok_<f>(SRC,FLAGS,s) (no throw) / rxfn_<f>(SRC,FLAGS,s) (result), where f = snake(F).
#     Used ONLY when (1) the JS F has exactly one parameter, and (2) the callback pair F == f is itself PROVEN by e2e: the cache
#     e2e/cache/p2g_pv4_<lib>_<F>_<sha>.json (sha of F's own typed file) says PROVEN and the text of `pub fn f` in the file being
#     proven is exactly the text in F's proven file. Else UNKNOWN. ASSUMED: rtlib re_replace_fn calls the closure on the same
#     matches in the same order as V8 and stops at the first Err like V8 stops at the first throw (checked exhaustive-bounded, pr3/tools/rechk).
def _snake(n):
    import re as _re
    r = _re.sub(r'[^\w]', '_', n); r = _re.sub(r'([a-z0-9])([A-Z])', lambda m: m.group(1) + '_' + m.group(2), r).lower()
    return ('_' + r) if r[:1].isdigit() else r


def _fn_text(src, name):
    i = src.find('pub fn %s(' % name)
    if i < 0: return None
    j = src.index('{', i); d = 0
    for k in range(j, len(src)):
        if src[k] == '{': d += 1
        elif src[k] == '}':
            d -= 1
            if d == 0: return src[i:k + 1]
    return None


CUR = {'lib': None, 'text': None}


def callback_proven(lib, jsname, cur_text):
    import hashlib, json, os
    AI = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/')
    f = AI + 't4/ty1/out/rust/%s__%s.rs' % (lib, jsname.replace('.', '_'))
    if not os.path.exists(f) or cur_text is None: return False
    sha = hashlib.sha256(open(f, 'rb').read()).hexdigest()[:16]
    c = AI + 'e2e/cache/p2g_pv4_%s_%s_%s.json' % (lib, jsname, sha)
    if not os.path.exists(c) or json.load(open(c)).get('verdict') != 'PROVEN': return False
    a = _fn_text(open(f, encoding='utf8').read(), _snake(jsname)); b = _fn_text(cur_text, _snake(jsname))
    return a is not None and a == b


def install_b4():
    import sys, engine, rust3
    from sem import JV, uf, SEQ, BoolSort, sv, to_str, to_prim
    from engine import Unsupported, Br, H
    if getattr(engine, '_pr3b4', False): return
    if len(sys.argv) > 5 and sys.argv[1] == 'one':
        CUR['lib'] = sys.argv[3]
        try: CUR['text'] = open(sys.argv[5], encoding='utf-8-sig').read()
        except Exception: pass

    def model(self, src, fl, s, fname, st):
        ok = uf('rxfn_ok_%s' % fname, SEQ, SEQ, SEQ, BoolSort())(src, fl, s)
        out = []
        for t, s2 in self.split(ok, st):
            if t: out.append(Br('v', JV.str(uf('rxfn_%s' % fname, SEQ, SEQ, SEQ, SEQ)(src, fl, s)), s2))
            else: out.append(Br('throw', s2.alloc(H('err', cls='Error', props={})), s2))
        return out
    E = engine.Engine
    old_m = E.e_mcall

    def e_mcall(self, e, st):
        recv, name, args = e[1], e[2], e[3]
        if name == 'replace' and len(args) == 2 and args[1][0] == 'var' and args[1][1] in self.fndefs and not self.is_local(args[1][1], st) and not (len(e) > 4 and e[4]):
            F = args[1][1]
            if len(self.fndefs[F]['params']) != 1: raise Unsupported('replace callback with more parameters')
            if not callback_proven(CUR['lib'], F, CUR['text']): raise Unsupported('replace callback %s not proven' % F)

            def k(vals, s):
                h = self.rx_of(vals[1], s)
                if h is None or tag(vals[0]) != 'str': raise Unsupported('replace callback receiver')
                return model(self, JV.s(h.props['src']), JV.s(h.props['flags']), JV.s(vals[0]), _snake(F), s)
            from sem import tag
            return self.eval_list([recv, args[0]], st, k)
        return old_m(self, e, st)
    E.e_mcall = e_mcall
    R = rust3.Rust3Engine
    old_r = R.e_rcall

    def e_rcall(self, e, st):
        if e[1] == 're_replace_fn' and len(e[2]) == 3 and e[2][2][0] == 'pr3_cbref':
            a0 = e[2][0]
            if a0[0] != 'rcall' or a0[1] != 're_lit' or len(a0[2]) != 2 or a0[2][1][0] != 'rstrlit': raise Unsupported('re_replace_fn regex shape')
            src = _lit_units(a0[2][0]); fl = a0[2][1][1]; f = e[2][2][1]
            if src is None or f not in self.fndefs: raise Unsupported('re_replace_fn shape')
            return self.eval_list([e[2][1]], st, lambda vals, s: model(self, JV.s(sv(src)), JV.s(sv(fl)), JV.s(vals[0]), f, s))
        return old_r(self, e, st)
    R.e_rcall = e_rcall
    P = rust3.P3
    old_atom = P.p_atom

    def p_atom(self):
        k, v = self.peek()
        if k == 'op' and v == '|':
            want = ['|', None, ':', 'S', '|', '->', 'Result', '<', 'S', ',', 'JsErr', '>', '{', None, '(', '&', None, ')', '}']
            got = [self.peek(j)[1] for j in range(len(want))]
            if all(w is None or w == g for w, g in zip(want, got)) and got[1] == got[16]:
                self.i += len(want); return ['pr3_cbref', got[13]]
        return old_atom(self)
    P.p_atom = p_atom
    engine._pr3b4 = True


def install_reconst():
    """B4b: a regex argument written as a call of a parameterless module function whose whole body is `re_lit(LIT, "FLAGS")`
    (how t4 prints a module-level regex constant) is read as that re_lit literal. Pure rewrite of the call by its body."""
    import rust3
    R = rust3.Rust3Engine
    if getattr(R, '_pr3rc', False): return
    old = R.e_rcall

    def e_rcall(self, e, st):
        if e[1] in ('re_test', 're_replace', 're_replace_fn', 're_match', 're_match_g', 're_split') and e[2]:
            a0 = e[2][0]
            if a0[0] == 'rcall' and a0[1] in self.fndefs and not a0[2]:
                b = self.fndefs[a0[1]]['body']
                if len(b) == 1 and b[0][0] == 'return_tail' and b[0][1][0] == 'rcall' and b[0][1][1] == 're_lit' and not self.fndefs[a0[1]]['params']:
                    e = [e[0], e[1], [b[0][1]] + list(e[2][1:])] + list(e[3:])
        return old(self, e, st)
    R.e_rcall = e_rcall
    R._pr3rc = True


def install_retest():
    """B4c: one name for 'regex test'. JS /SRC/FLAGS.test(s) written inline, JS test on a regex object, and Rust
    re_test(&re_lit(SRC, FLAGS), s) all become rx_test(SRC, FLAGS, s) (pv4 used rx_<src>_<flags>(s) for the inline JS form and
    the Rust form, rx_test(src, flags, s) for regex objects: the same function of (pattern, flags, text) under two names)."""
    import engine, rust3
    from sem import JV, uf, SEQ, BoolSort, sv, to_str, to_prim
    from engine import Unsupported
    if getattr(engine, '_pr3rt', False): return
    E = engine.Engine
    old_m = E.e_mcall

    def e_mcall(self, e, st):
        recv, name, args = e[1], e[2], e[3]
        if recv[0] == 'regex' and name == 'test' and len(args) == 1 and not any(c in recv[2] for c in 'gy'):
            src, fl = recv[1], recv[2]
            return self.eval_list(args, st, lambda vals, s: self.V(JV.bool(uf('rx_test', SEQ, SEQ, SEQ, BoolSort())(JV.s(sv(src)), JV.s(sv(fl)), to_str(to_prim(vals[0])))), s))
        return old_m(self, e, st)
    E.e_mcall = e_mcall
    R = rust3.Rust3Engine
    old_r = R.e_rcall

    def e_rcall(self, e, st):
        if e[1] == 're_test' and len(e[2]) == 2:
            a0 = e[2][0]
            if a0[0] == 'rcall' and a0[1] == 're_lit' and len(a0[2]) == 2 and a0[2][1][0] == 'rstrlit':
                src = _lit_units(a0[2][0]); fl = a0[2][1][1]
                if src is not None and not any(c in fl for c in 'gy'):
                    return self.eval_list(e[2][1:], st, lambda vals, s: self.V(JV.bool(uf('rx_test', SEQ, SEQ, SEQ, BoolSort())(JV.s(sv(src)), JV.s(sv(fl)), to_str(to_prim(vals[0])))), s))
        return old_r(self, e, st)
    R.e_rcall = e_rcall
    engine._pr3rt = True


def install_import():
    """B5: JS `import { a as b } from './x.js'` (relative path): b is x.js's top-level constant a, when that constant is a literal
    (regex / number / string / boolean). The other file's lifted program comes from pv4/data/terms.json (same lifter output the
    prover already uses). The importing file is found by its import statement; if two files in different folders have the same
    statement the import is refused (UNKNOWN). Functions are not imported (UNKNOWN as before)."""
    import json, os, engine
    from engine import Unsupported
    E = engine.Engine
    if getattr(E, '_pr3imp', False): return
    D = {}
    old = E.index_top

    def index_top(self, s):
        if s and s[0] == 'import' and isinstance(s[1], str) and s[1].startswith('.'):
            if not D: D.update(json.load(open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/pv4/data/terms.json'), encoding='utf-8'))['progs'])
            targets = {os.path.normpath(os.path.join(os.path.dirname(f), s[1])).replace(chr(92), '/') for f, p in D.items() if any(x == s for x in p)}
            if len(targets) != 1: raise Unsupported('import: cannot tell the importing file')
            t = targets.pop(); p2 = D.get(t)
            if p2 is None: return      # PR4: file not lifted -> names stay undefined (a use of them is refused later, as before B5)
            tmp = E.__new__(E); tmp.fndefs = {}; tmp.vardefs = {}; tmp.math_alias = {}
            for x in p2:
                if x and x[0] != 'import': old(tmp, x)
            for loc, ex in s[2]:
                v = tmp.vardefs.get(ex)
                if v is not None and v[0] in ('regex', 'num', 'str', 'bool') and loc not in self.vardefs and loc not in self.fndefs:
                    self.vardefs[loc] = v
            return
        return old(self, s)
    E.index_top = index_top
    E._pr3imp = True


HELPER_SHA = {'pr3_num_to_str_radix': '5f47dec7e011bcad145584874d9f0e2053892f1509d770eb8e015e812157ea26', 'pr3_parse_float': '60a5be631926703c07c8c7604838713b489ebea9880c0b0c3309da865374807c', 'pr3_replace_lit': '0a6a2755c4791c2a57e46be9e2f0facf6533d7996872e4fa3b457a70c1f74392'}


def install_b6():
    """B6: printed helpers (t4/ty1/tprint.mjs PR3_HELPERS) modelled by name, body not run:
    pr3_parse_float(s) = the SAME unknown function parseFloat(s) the JS side uses (ASSUMED; checked vs node, pr3/tools/rechk/check_hlp.mjs);
    pr3_replace_lit(s, p, r) = z3 Replace(s, p, r) = the JS side's model of s.replace(p, r) for a string p and a $-free string r."""
    import rust3
    from sem import JV, uf, SEQ, F64, Replace, dbl
    R = rust3.Rust3Engine
    if getattr(R, '_pr3b6', False): return
    old = R.e_rcall

    def e_rcall(self, e, st):
        if e[1] == 'pr3_parse_float' and len(e[2]) == 1 and e[1] in getattr(rust3, '_PR3_HELPERS_OK', ()):
            return self.eval_list(e[2], st, lambda vals, s: self.V(JV.num(uf('parseFloat', SEQ, F64)(JV.s(vals[0]))), s))
        if e[1] == 'pr3_num_to_str_radix' and len(e[2]) == 2 and e[1] in getattr(rust3, '_PR3_HELPERS_OK', ()) and e[2][1][0] == 'rint':
            r = e[2][1][1]
            return self.eval_list(e[2][:1], st, lambda vals, s: self.V(JV.str(uf('num_radix', F64, F64, SEQ)(JV.n(vals[0]), dbl(float(r)))), s))
        if e[1] in ('s_to_upper', 's_to_lower') and len(e[2]) == 1 and e[1] not in self.fndefs:   # B8: same unknown function as the JS side's toUpperCase / toLowerCase
            nm = 'str_toUpperCase' if e[1] == 's_to_upper' else 'str_toLowerCase'
            return self.eval_list(e[2], st, lambda vals, s: self.V(JV.str(uf(nm, SEQ, SEQ)(JV.s(vals[0]))), s))
        if e[1] == 'pr3_replace_lit' and len(e[2]) == 3 and e[1] in getattr(rust3, '_PR3_HELPERS_OK', ()):
            return self.eval_list(e[2], st, lambda vals, s: self.V(JV.str(Replace(JV.s(vals[0]), JV.s(vals[1]), JV.s(vals[2]))), s))
        return old(self, e, st)
    R.e_rcall = e_rcall
    old_p3 = rust3.parse3

    def parse3(text):   # the helper bodies are not parsed (calls are modelled by name above); every other function is parsed as before
        import hashlib
        rust3._PR3_HELPERS_OK = set()
        for nm in ('pr3_parse_float', 'pr3_replace_lit', 'pr3_num_to_str_radix'):
            t = _fn_text(text, nm)
            if t is not None and hashlib.sha256(t.encode()).hexdigest() == HELPER_SHA[nm]:   # only the checked text (a changed helper is parsed and run as code)
                text = text.replace(t, ''); rust3._PR3_HELPERS_OK.add(nm)
        return old_p3(text)
    rust3.parse3 = parse3
    R._pr3b6 = True


def install_b8():
    """B8: JS x.toString(R) for a number x and a literal radix R (2..36, not 10) = unknown function num_radix(x, R); the Rust helper
    pr3_num_to_str_radix (port of V8 DoubleToRadixCString, sha-locked) is the same function (checked vs node, pr3/tools/rechk/check_radix.mjs)."""
    import engine
    from sem import JV, uf, SEQ, F64, dbl, tag
    E = engine.Engine
    if getattr(E, '_pr3b8', False): return
    old = E.e_mcall

    def e_mcall(self, e, st):
        recv, name, args = e[1], e[2], e[3]
        if name == 'toString' and len(args) == 1 and args[0][0] == 'num' and float(args[0][1]).is_integer() and 2 <= args[0][1] <= 36 and args[0][1] != 10 and not (len(e) > 4 and e[4]):
            r = float(args[0][1])
            def k(v, s):
                if tag(v) != 'num': raise engine.Unsupported('toString(radix) on a non-number')
                return self.V(JV.str(uf('num_radix', F64, F64, SEQ)(JV.n(v), dbl(r))), s)
            return self.bind(self.ev(recv, st), k)
        return old(self, e, st)
    E.e_mcall = e_mcall
    E._pr3b8 = True


def install_match():
    """B9: Rust `match X { None => A, Some(v) => B }` on an Option (either arm order, optional trailing commas) is read as:
    if X is None then A else B with v bound to the value (Option = undefined | value, as everywhere in rust3). Arms that contain a
    `return` are refused (UNKNOWN). As a statement the arms' values are dropped."""
    import rust3
    from sem import JV
    from engine import Unsupported
    P = rust3.P3
    if getattr(P, '_pr3m', False): return
    old_atom = P.p_atom

    def parse_match(self):
        self.need('match'); x = self.expr(); self.need('{'); arms = {}
        for _ in range(2):
            k = self.nxt()[1]
            if k == 'None': self.need('='); self.need('>'); arms['none'] = self.expr()
            elif k == 'Some':
                self.need('('); v = self.nxt()[1]; self.need(')'); self.need('='); self.need('>'); arms['some'] = (v, self.expr())
            else: raise Unsupported('match pattern ' + str(k))
            self.eat(',')
        self.need('}')
        if set(arms) != {'none', 'some'}: raise Unsupported('match arms')
        if "['return'" in repr(arms): raise Unsupported('return inside a match arm')
        return ['rmatchopt', x, arms['none'], arms['some'][0], arms['some'][1]]

    def p_atom(self):
        k, v = self.peek()
        if k == 'id' and v == 'match': return parse_match(self)
        return old_atom(self)
    P.p_atom = p_atom
    old_stmt = P.stmt

    def stmt(self, allow_tail=False):
        k, v = self.peek()
        if k == 'id' and v == 'match':
            e = parse_match(self)
            if self.is_('}') and allow_tail: return ['TAIL', e]
            self.eat(';'); return [['expr', e]]
        return old_stmt(self, allow_tail)
    P.stmt = stmt
    R = rust3.Rust3Engine

    def e_rmatchopt(self, e, st):
        _, x, none_e, var, some_e = e

        def k(v, s):
            out = []
            for t, s2 in self.split(JV.is_undef(v), s):
                if t: out += self.ev(none_e, s2)
                else:
                    s2.scopes.append({var: v})
                    for b in self.ev(some_e, s2):
                        b.st.scopes.pop(); out.append(b)
            return out
        return self.bind(self.ev(x, st), k)
    R.e_rmatchopt = e_rmatchopt
    P._pr3m = True
