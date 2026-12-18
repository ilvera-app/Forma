"""PR2 step 4 (PLAN_95 step 2 first slice): the prover models a Rust enum for 'one value with two types' (t4 type Uni<a|b>).
t4 prints Uni<num|str> as `enum UNumStr { Num(f64), Str(S) }`; its exe writes {"n":..}/{"s":..}/{"b":..} (same as t4/gate/judge.mjs).
Model (erasure): `U..::Num(x)` is the JS number x, `U..::Str(s)` the JS string s, `U..::Bool(b)` the JS boolean b. This is exactly the
judge's encoding of a JS value of that type, so comparing with the lifted JS value is the same comparison the replay does.
Only RETURN types are supported here (no Uni parameters). Also: js_parse_int(s, r) is modelled by the SAME unknown function the JS side
uses for parseInt(s, r) (ASSUMED equal; checked exhaustive-bounded vs node by pr2/tools/parseint_check.py)."""
import re

ALT = {'num': 'Num', 'str': 'Str', 'bool': 'Bool'}


def install():
    import rust3, types3
    from sem import JV
    from engine import Unsupported
    if getattr(types3, '_uni', False):
        return
    # ---- types: parse 'Uni<num|str>' (also inside Option/Vec/records via the original parser by pre-check on the whole string only)
    old_parse = types3.parse_type

    def parse_type(s):
        m = re.fullmatch(r'\s*Uni<((?:num|str|bool)(?:\|(?:num|str|bool))+)>\s*', s)
        if m: return ('uni', tuple(m.group(1).split('|')))
        return old_parse(s)
    types3.parse_type = parse_type
    old_rs = types3.ret_supported
    types3.ret_supported = lambda t: True if (isinstance(t, tuple) and t[0] == 'uni') else old_rs(t)
    old_sup = types3.supported
    types3.supported = lambda t: False if (isinstance(t, tuple) and t[0] == 'uni') else old_sup(t)
    old_dec = types3.dec_val

    def dec_val(j, t):
        if isinstance(t, tuple) and t[0] == 'uni':
            k = list(j)[0]; inner = {'n': 'num', 's': 'str', 'b': 'bool'}[k]
            if inner not in t[1]: raise Unsupported('uni tag')
            return old_dec(j[k], inner)
        return old_dec(j, t)
    types3.dec_val = dec_val
    # ---- Rust parser: skip `pub enum Name { A(T), B(T), }` items (only enums whose variants are Num/Str/Bool of one field)
    old_p3 = rust3.parse3
    ENUM = re.compile(r'#\[derive\([^\]]*\)\]\s*pub enum (U\w+) \{\s*((?:(?:Num\(f64\)|Str\(S\)|Bool\(bool\)),\s*)+)\}')

    def parse3(text):
        a = text.index('use rtlib::*;') + 14
        b = text.index('#[allow(dead_code)] #[derive(Debug, Clone)] enum J')
        user = text[a:b]
        names = ENUM.findall(user)
        if names:
            user = ENUM.sub('', user)
            text = text[:a] + user + text[b:]
        r = old_p3(text)
        rust3._UNI_ENUMS = {n for n, _ in names} | getattr(rust3, '_UNI_ENUMS', set())
        return r
    rust3.parse3 = parse3
    # ---- enum constructors + js_parse_int
    E = rust3.Rust3Engine
    old = E.rhelper

    def rhelper(self, name, vals):
        if '::' in name:
            en, var = name.split('::', 1)
            if en in getattr(rust3, '_UNI_ENUMS', set()) and var in ('Num', 'Str', 'Bool') and len(vals) == 1:
                want = {'Num': 'num', 'Str': 'str', 'Bool': 'bool'}[var]
                if rust3.tag(vals[0]) not in (want, None): raise Unsupported('enum payload')
                return vals[0]
        if name == 'js_parse_int' and len(vals) == 2:
            from sem import uf, SEQ, F64
            return JV.num(uf('parseInt2', SEQ, JV, F64)(JV.s(vals[0]), vals[1]))
        return old(self, name, vals)
    E.rhelper = rhelper
    types3._uni = True
