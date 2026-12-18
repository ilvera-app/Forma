"""Transformations of LW1 function terms (JSON lists).
SIMP   = sound simplifications / restructurings (the 'rebuilt concept version').
UNSAFE = plausible but sometimes wrong rewrites (what a careless model might propose).
MUT    = planted bugs.
All are blind to the prover: the prover must decide equal / different by itself."""
import copy, math, random

SPECIAL = {'NaN', 'Infinity', '-Infinity', '-0'}


def is_term(t): return isinstance(t, list) and t and isinstance(t[0], str)


def numval(t):
    if is_term(t) and t[0] == 'num' and isinstance(t[1], (int, float)) and not isinstance(t[1], bool): return float(t[1])
    return None


def mknum(x):
    if x != x: return ['num', 'NaN']
    if x == math.inf: return ['num', 'Infinity']
    if x == -math.inf: return ['num', '-Infinity']
    if x == 0 and math.copysign(1, x) < 0: return ['num', '-0']
    return ['num', int(x) if x == int(x) and abs(x) < 2 ** 53 else x]


def map_post(t, f):
    """rebuild t bottom-up applying f to every term node"""
    if isinstance(t, list):
        if is_term(t):
            n = [t[0]] + [map_post(c, f) for c in t[1:]]
            r = f(n)
            return n if r is None else r
        return [map_post(c, f) for c in t]
    if isinstance(t, dict): return {k: map_post(v, f) for k, v in t.items()}
    return t


def contains_tag(t, tags):
    if isinstance(t, list):
        if is_term(t) and t[0] in tags: return True
        return any(contains_tag(c, tags) for c in t)
    if isinstance(t, dict): return any(contains_tag(v, tags) for v in t.values())
    return False


def ends_abrupt(s):
    if not is_term(s): return False
    if s[0] in ('return', 'throw', 'break', 'continue'): return True
    if s[0] == 'block' and s[1]: return ends_abrupt(s[1][-1])
    return False


def single_ret(s):
    if is_term(s) and s[0] == 'return' and s[1] is not None: return s[1]
    if is_term(s) and s[0] == 'block' and len(s[1]) == 1: return single_ret(s[1][0])
    return None


def pure_atom(e): return is_term(e) and e[0] in ('var', 'num', 'str', 'bool')


# ------------------------------------------------------------------ SIMP (sound)
def simp_node(t):
    k = t[0]
    if k == 'un' and t[1] == 'not' and is_term(t[2]) and t[2][0] == 'bin':
        o = t[2]
        m = {'seq': 'sne', 'sne': 'seq', 'leq': 'lne', 'lne': 'leq'}
        if o[1] in m: return ['bin', m[o[1]], o[2], o[3]]
    if k == 'bin' and t[1] in ('add', 'sub', 'mul'):
        a, b = numval(t[2]), numval(t[3])
        if a is not None and b is not None:
            r = a + b if t[1] == 'add' else a - b if t[1] == 'sub' else a * b
            if r == r and abs(r) != math.inf: return mknum(r)
    if k == 'bin' and t[1] == 'add' and is_term(t[2]) and is_term(t[3]) and t[2][0] == 'str' and t[3][0] == 'str': return ['str', t[2][1] + t[3][1]]
    if k == 'and' and is_term(t[1]) and t[1][0] == 'bool': return t[2] if t[1][1] else t[1]
    if k == 'or' and is_term(t[1]) and t[1][0] == 'bool': return t[1] if t[1][1] else t[2]
    if k == 'cond' and is_term(t[1]) and t[1][0] == 'bool': return t[2] if t[1][1] else t[3]
    if k == 'assign' and t[1] == '=' and is_term(t[2]) and t[2][0] == 'var' and is_term(t[3]) and t[3][0] == 'bin' and t[3][1] in ('add', 'sub', 'mul') and t[3][2] == t[2]:
        return ['assign', {'add': '+=', 'sub': '-=', 'mul': '*='}[t[3][1]], t[2], t[3][3]]
    if k == 'bin' and t[1] == 'seq' and is_term(t[3]) and t[3][0] == 'undef' and is_term(t[2]) and t[2][0] == 'var' and t[2][1] != 'undefined':
        return ['bin', 'seq', ['un', 'typeof', t[2]], ['str', 'undefined']]
    if k == 'bin' and t[1] == 'lne' and is_term(t[3]) and t[3][0] == 'null' and is_term(t[2]) and t[2][0] == 'var':
        return ['un', 'not', ['or', ['bin', 'seq', t[2], ['null']], ['bin', 'seq', t[2], ['undef']]]]
    if k == 'bin' and t[1] == 'mul' and pure_atom(t[2]) and pure_atom(t[3]) and t[2] != t[3] and t[2][0] != 'str' and t[3][0] != 'str':
        return ['bin', 'mul', t[3], t[2]]
    if k == 'un' and t[1] == 'not' and is_term(t[2]) and t[2][0] == 'or':   # De Morgan
        return ['and', ['un', 'not', t[2][1]], ['un', 'not', t[2][2]]]
    if k == 'if':
        c, T, E = t[1], t[2], (t[3] if len(t) > 3 else None)
        if is_term(c) and c[0] == 'un' and c[1] == 'not' and is_term(c[2]) and c[2][0] == 'un' and c[2][1] == 'not': c = c[2][2]
        if E is not None:
            a, b = single_ret(T), single_ret(E)
            if a is not None and b is not None: return ['return', ['cond', c, a, b]]
            if ends_abrupt(T): return ['block', [['if', c, T, None]] + (E[1] if is_term(E) and E[0] == 'block' else [E])]
        if c is not t[1]: return ['if', c, T, E]
    if k == 'block' and len(t[1]) == 1 and is_term(t[1][0]) and t[1][0][0] in ('expr', 'return', 'if', 'throw', 'break', 'continue'): return t[1][0]
    if k == 'for':
        init, c, u, body = t[1], t[2], t[3], t[4]
        if not contains_tag(body, {'continue'}):
            wb = [body] + ([['expr', u]] if u is not None else [])
            return ['block', ([init] if init is not None else []) + [['while', c if c is not None else ['bool', True], ['block', wb]]]]
    return None


def simplify_fn(fn):
    out = copy.deepcopy(fn)
    for _ in range(4):
        new = map_post(out, simp_node)
        if new == out: break
        out = new
    return out


# ------------------------------------------------------------------ rules: (name, rewrite(node)->node|None)
def r_unsafe_swapadd(t):
    if t[0] == 'bin' and t[1] == 'add': return ['bin', 'add', t[3], t[2]]
def r_unsafe_lt_not_ge(t):
    m = {'lt': 'ge', 'gt': 'le', 'le': 'gt', 'ge': 'lt'}
    if t[0] == 'bin' and t[1] in m: return ['un', 'not', ['bin', m[t[1]], t[2], t[3]]]
def r_unsafe_add0(t):
    if t[0] == 'bin' and t[1] in ('add', 'sub') and numval(t[3]) == 0 and not (is_term(t[3]) and t[3][1] == '-0'): return t[2]
    if t[0] == 'bin' and t[1] == 'mul' and numval(t[3]) == 1: return t[2]
def r_unsafe_inc(t):
    if t[0] == 'expr' and is_term(t[1]) and t[1][0] == 'update' and is_term(t[1][3]) and t[1][3][0] == 'var':
        return ['expr', ['assign', '+=' if t[1][1] == '++' else '-=', t[1][3], ['num', 1]]]
def r_unsafe_for_while(t):
    if t[0] == 'for':
        init, c, u, body = t[1], t[2], t[3], t[4]
        wb = [body] + ([['expr', u]] if u is not None else [])
        return ['block', ([init] if init is not None else []) + [['while', c if c is not None else ['bool', True], ['block', wb]]]]
def r_unsafe_sub_add(t):
    if t[0] == 'bin' and t[1] == 'sub': return ['bin', 'add', t[2], ['un', 'neg', t[3]]]
def r_unsafe_seq_leq(t):
    if t[0] == 'bin' and t[1] in ('seq', 'sne'): return ['bin', 'leq' if t[1] == 'seq' else 'lne', t[2], t[3]]
def r_unsafe_div_recip(t):
    if t[0] == 'bin' and t[1] == 'div': return ['bin', 'mul', t[2], ['bin', 'div', ['num', 1], t[3]]]
def r_unsafe_dbl(t):
    if t[0] == 'bin' and t[1] == 'mul' and numval(t[3]) == 2.0: return ['bin', 'add', t[2], t[2]] if pure_atom(t[2]) else None
def r_unsafe_floor_bor(t):
    if t[0] == 'mcall' and t[1] == ['var', 'Math'] and t[2] == 'floor' and len(t[3]) == 1: return ['bin', 'bor', t[3][0], ['num', 0]]

UNSAFE = [('swap-add-operands', r_unsafe_swapadd), ('lt-as-not-ge', r_unsafe_lt_not_ge), ('drop-plus-0', r_unsafe_add0), ('inc-as-plus-assign', r_unsafe_inc),
          ('for-to-while-even-with-continue', r_unsafe_for_while), ('sub-as-add-neg', r_unsafe_sub_add), ('strict-eq-as-loose', r_unsafe_seq_leq),
          ('div-as-mul-recip', r_unsafe_div_recip), ('double-as-add-self', r_unsafe_dbl), ('floor-as-or-0', r_unsafe_floor_bor)]


def m_opswap(t):
    m = {'add': 'sub', 'sub': 'add', 'mul': 'div', 'div': 'mul', 'lt': 'le', 'le': 'lt', 'gt': 'ge', 'ge': 'gt', 'seq': 'sne', 'sne': 'seq', 'leq': 'lne', 'lne': 'leq', 'band': 'bor', 'bor': 'band', 'shl': 'shr', 'mod': 'mul'}
    if t[0] == 'bin' and t[1] in m: return ['bin', m[t[1]], t[2], t[3]]
def m_lt_gt(t):
    if t[0] == 'bin' and t[1] in ('lt', 'gt'): return ['bin', 'gt' if t[1] == 'lt' else 'lt', t[2], t[3]]
def m_num(t):
    v = numval(t)
    if v is not None and v == v: return mknum(v + 1)
def m_andor(t):
    if t[0] in ('and', 'or'): return ['or' if t[0] == 'and' else 'and', t[1], t[2]]
def m_str(t):
    if t[0] == 'str' and len(t) == 2 and isinstance(t[1], str): return ['str', t[1] + 'x']
def m_bool(t):
    if t[0] == 'bool': return ['bool', not t[1]]
def m_ifneg(t):
    if t[0] == 'if': return ['if', ['un', 'not', t[1]], t[2], t[3] if len(t) > 3 else None]
def m_retundef(t):
    if t[0] == 'return' and t[1] is not None: return ['return', ['undef']]
def m_negdrop(t):
    if t[0] == 'un' and t[1] == 'neg': return t[2]
def m_mcall(t):
    m = {'slice': 'substring', 'substring': 'slice', 'indexOf': 'lastIndexOf', 'toLowerCase': 'toUpperCase', 'toUpperCase': 'toLowerCase', 'floor': 'ceil', 'ceil': 'floor', 'min': 'max', 'max': 'min', 'startsWith': 'endsWith', 'endsWith': 'startsWith', 'trimEnd': 'trimStart', 'trimStart': 'trimEnd', 'charAt': 'charCodeAt', 'round': 'floor', 'trunc': 'floor'}
    if t[0] == 'mcall' and isinstance(t[2], str) and t[2] in m: return ['mcall', t[1], m[t[2]]] + list(t[3:])
def m_incdec(t):
    if t[0] == 'update': return ['update', '--' if t[1] == '++' else '++', t[2], t[3]]
def m_dropand(t):
    if t[0] in ('and', 'or'): return t[1]
def m_breakcont(t):
    if t[0] == 'break' and t[1] is None: return ['continue', None]

MUT = [('op-swap', m_opswap), ('lt-gt', m_lt_gt), ('const+1', m_num), ('and-or', m_andor), ('string+x', m_str), ('bool-flip', m_bool), ('if-negate', m_ifneg),
       ('return-undefined', m_retundef), ('drop-negation', m_negdrop), ('method-swap', m_mcall), ('incdec-flip', m_incdec), ('drop-operand', m_dropand), ('break-to-continue', m_breakcont)]


def apply_nth(fn, rule, n):
    """apply rule at the n-th applicable node (pre-order). returns new fn or None"""
    cnt = [0]; done = [False]

    def go(t):
        if isinstance(t, list):
            if is_term(t):
                if not done[0]:
                    r = rule(t)
                    if r is not None:
                        if cnt[0] == n: done[0] = True; cnt[0] += 1; return r
                        cnt[0] += 1
                return [t[0]] + [go(c) for c in t[1:]]
            return [go(c) for c in t]
        if isinstance(t, dict): return {k: go(v) for k, v in t.items()}
        return t
    out = go(fn)
    return out if done[0] else None


def count_sites(fn, rule):
    cnt = [0]

    def go(t):
        if isinstance(t, list):
            if is_term(t):
                if rule(t) is not None: cnt[0] += 1
                for c in t[1:]: go(c)
            else:
                for c in t: go(c)
        elif isinstance(t, dict):
            for v in t.values(): go(v)
    go(fn)
    return cnt[0]


def enumerate_variants(fn, rules, kind, per_rule=1, seed=1):
    rnd = random.Random(seed); out = []
    for name, rule in rules:
        n = count_sites(fn, rule)
        if n == 0: continue
        picks = rnd.sample(range(n), min(per_rule, n))
        for p in picks:
            r = apply_nth(fn, rule, p)
            if r is not None and r != fn: out.append({'kind': kind, 'rule': name, 'site': p, 'fn': r})
    return out
