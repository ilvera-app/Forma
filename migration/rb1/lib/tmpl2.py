"""tmpl2.py (MG2): loop / search / string-building / coercion / Map-Set templates (real-like shapes, randomised). Each returns (scope keys, out key, tree).
A tree is (token, [kids]). B0 = innermost bound variable (loop element / index), B1 = accumulator (inside fold bodies)."""
import random
from sorts import ANYKEY
def T_(tok, *k): return (tok, list(k))
IN0, IN1, IN2 = T_('IN0'), T_('IN1'), T_('IN2'); B0, B1, B2 = T_('B0'), T_('B1'), T_('B2')
N = lambda v: T_('N:' + str(v)); S = lambda v: T_('S:' + v)
def add(a, b): return T_('add', a, b)
def sub(a, b): return T_('sub', a, b)
def mul(a, b): return T_('mul', a, b)
def eqn(a, b): return T_('eq:num', a, b)
def eqs(a, b): return T_('eq:str', a, b)
def ltn(a, b): return T_('lt:num', a, b)
def len_(a): return T_('slen', a)
def cat(a, b): return T_('cat', a, b)
def iff(c, a, b): return T_('if', c, a, b)
def sat(s, i): return T_('sat', s, i)
def code(c): return T_('P:s_charCodeAt', c, N(0))
CH = ['a', 'e', ' ', '-', '.', ',', '/', 'x', '_', 'A', '0', '1', ':']
SEP = [',', ' ', '-', '/', ', ', ':', ';', '.']
SMALL = [0, 1, 2, 3, 5, 10]

def pick(rnd, xs): return xs[rnd.randrange(len(xs))]
def wrap_num(rnd, t):
    c = rnd.random()
    if c < 0.65: return t
    if c < 0.75: return T_('P:m_abs', t)
    if c < 0.85: return add(t, N(pick(rnd, [1, 2, -1, 10])))
    if c < 0.93: return mul(t, N(pick(rnd, [2, 10, -1])))
    return iff(ltn(t, N(pick(rnd, [1, 2, 5]))), N(0), t)

def tmpl(rnd):
    if EXTRA_MODE and rnd.random() < 0.6: return tmpl_extra(rnd)
    c = rnd.randrange(52)
    ch = S(pick(rnd, CH)); sep = S(pick(rnd, SEP)); k = N(pick(rnd, SMALL))
    # ---------------- strings, per char
    if c == 0: return ['str'], 'num', wrap_num(rnd, T_('foldc', IN0, N(0), iff(eqs(B0, ch), add(B1, N(1)), B1)))
    if c == 1: return ['str', 'str'], 'num', T_('foldc', IN0, N(0), iff(eqs(B0, IN1), add(B1, N(1)), B1))
    if c == 2: return ['str'], 'str', T_('foldc', IN0, S(''), cat(B1, iff(eqs(B0, ch), S(pick(rnd, ['_', '', '-', ' '])), B0)))
    if c == 3: return ['str'], 'str', T_('foldc', IN0, S(''), cat(B0, B1))
    if c == 4: return ['str'], 'num', T_('foldc', IN0, N(0), add(B1, code(B0)))
    if c == 5: return ['str'], 'bool', T_(pick(rnd, ['somec', 'everyc']), IN0, pick(rnd, [eqs(B0, ch), T_('lt:num', code(B0), N(pick(rnd, [48, 58, 97, 65, 128]))), T_('P:s_includes', S(pick(rnd, ['abc', '0123456789', ' -_.', 'aeiou'])), B0)]))
    if c == 6: return ['str'], 'num', T_('findic', IN0, pick(rnd, [eqs(B0, ch), T_('lt:num', code(B0), N(pick(rnd, [48, 65, 97, 33])))]))
    if c == 7: return ['str'], 'num', T_('ssize', T_('foldc', IN0, T_('snew'), T_('sadd', B1, B0)))
    if c == 8: return ['str'], 'num', T_('msize', T_('foldc', IN0, T_('mnew'), T_('mset', B1, B0, T_('up:num', N(1)))))
    if c == 9: return ['str'], 'num', T_('foldc', IN0, N(0), add(mul(B1, N(10)), sub(code(B0), N(48))))
    if c == 10: return ['str'], 'num', T_('get:R{x:num,y:num}.' + pick(rnd, ['x', 'y']), T_('foldc', IN0, T_('REC:R{x:num,y:num}', N(0), N(0)), T_('REC:R{x:num,y:num}', iff(eqs(B0, ch), add(T_('get:R{x:num,y:num}.x', B1), N(1)), T_('get:R{x:num,y:num}.x', B1)), add(T_('get:R{x:num,y:num}.y', B1), N(1)))))
    if c == 11: return ['str'], 'str', T_('foldc', IN0, S(''), cat(B1, cat(B0, ch)))
    if c == 12: return ['str', 'num'], 'num', T_('foldn', IN1, N(0), add(B1, iff(eqs(sat(IN0, B0), ch), N(1), N(0))))
    if c == 13: return ['str'], 'num', T_('foldn', len_(IN0), N(0), add(B1, code(sat(IN0, B0))))
    if c == 14: return ['str'], 'str', T_('foldn', len_(IN0), S(''), cat(sat(IN0, sub(sub(len_(IN0), B0), N(1))), B1))
    if c == 15: return ['str'], 'bool', T_('everyn', T_('floor', T_('div', len_(IN0), N(2))), eqs(sat(IN0, B0), sat(IN0, sub(sub(len_(IN0), B0), N(1)))))
    # ---------------- ranges
    if c == 16: return ['num'], 'num', wrap_num(rnd, T_('foldn', IN0, N(0), add(B1, pick(rnd, [B0, mul(B0, B0), add(B0, N(1)), iff(eqn(T_('mod', B0, N(2)), N(0)), B0, N(0))]))))
    if c == 17: return ['num'], 'num', T_('foldn', IN0, N(1), mul(B1, add(B0, N(1))))
    if c == 18: return ['str', 'num'], 'str', T_('foldn', IN1, S(''), cat(B1, IN0))
    if c == 19: return ['num'], 'str', T_('foldn', IN0, S(''), cat(B1, T_('tostr', B0)))
    if c == 20: return ['num'], 'str', T_('foldn', IN0, S(''), iff(eqs(B1, S('')), T_('tostr', B0), cat(cat(B1, sep), T_('tostr', B0))))
    if c == 21: return ['num'], 'bool', T_('everyn', IN0, T_('not', eqn(T_('mod', IN0, add(B0, N(2))), N(0)))) if rnd.random() < 0.5 else T_('somen', IN0, eqn(T_('mod', IN0, add(B0, N(2))), N(0)))
    if c == 22: return ['num'], 'num', T_('findin', IN0, T_('lt:num', N(pick(rnd, [20, 50, 100, 10])), mul(B0, B0)))
    if c == 23: return ['str', 'num'], 'str', T_('foldn', sub(IN1, len_(IN0)), IN0, cat(S(pick(rnd, ['0', ' ', '-', '*'])), B1))
    if c == 24: return ['num', 'num'], 'num', T_('foldn', IN1, IN0, add(B1, iff(ltn(B0, N(3)), N(1), N(2))))
    # ---------------- lists
    if c == 25: return ['L<num>'], 'num', wrap_num(rnd, T_('fold:num', IN0, N(0), add(B1, pick(rnd, [B0, mul(B0, B0), iff(ltn(N(pick(rnd, SMALL)), B0), B0, N(0))]))))
    if c == 26: return ['L<num>'], 'num', T_('fold:num', IN0, N(pick(rnd, [-1, 0])), iff(ltn(B1, B0), B0, B1))
    if c == 27: return ['L<num>'], 'num', T_('fold:num', IN0, N(0), add(B1, iff(ltn(B0, N(pick(rnd, SMALL))), N(1), N(0))))
    if c == 28: return ['L<str>'], 'str', T_('fold:str', IN0, S(''), cat(B1, B0))
    if c == 29: return ['L<str>'], 'str', T_('fold:str', IN0, S(''), iff(eqs(B1, S('')), B0, cat(cat(B1, sep), B0)))
    if c == 30: return ['L<str>', 'str'], 'num', T_('fold:str', IN0, N(0), iff(eqs(B0, IN1), add(B1, N(1)), B1))
    if c == 31: return ['L<str>', 'str'], 'num', T_('findi:str', IN0, eqs(B0, IN1))
    if c == 32: return ['L<num>', 'num'], 'bool', T_(pick(rnd, ['some:num', 'every:num']), IN0, pick(rnd, [eqn(B0, IN1), ltn(B0, IN1), ltn(IN1, B0)]))
    if c == 33: return ['L<num>', 'num'], 'num', T_('find:num', IN0, ltn(IN1, B0), N(pick(rnd, [-1, 0])))
    if c == 34: return ['L<str>'], 'num', T_('ssize', T_('fold:str', IN0, T_('snew'), T_('sadd', B1, B0)))
    if c == 35: return ['L<num>'], 'num', T_('ssize', T_('fold:num', IN0, T_('snew'), T_('saddn', B1, B0)))
    if c == 36: return ['L<str>', 'str'], 'bool', T_('shas', T_('fold:str', IN0, T_('snew'), T_('sadd', B1, B0)), IN1)
    if c == 37: return ['L<str>'], 'num', T_('msize', T_('fold:str', IN0, T_('mnew'), T_('mset', B1, B0, T_('up:num', N(1)))))
    if c == 38: return ['L<num>'], 'num', T_('get:R{x:num,y:num}.' + pick(rnd, ['x', 'y']), T_('fold:num', IN0, T_('REC:R{x:num,y:num}', N(0), N(0)), T_('REC:R{x:num,y:num}', add(T_('get:R{x:num,y:num}.x', B1), B0), add(T_('get:R{x:num,y:num}.y', B1), N(1)))))
    if c == 39: return ['L<num>'], 'num', T_('foldn', T_('llen:num', IN0), N(0), add(B1, T_('lget', IN0, B0, N(0))))
    if c == 40: return ['L<str>'], 'num', T_('fold:str', IN0, N(0), add(B1, len_(B0)))
    if c == 41: return ['L<str>'], 'str', T_('fold:str', IN0, S(''), iff(ltn(len_(B1), len_(B0)), B0, B1))
    # ---------------- coercion / string building
    if c == 42: return ['str'], 'num', pick(rnd, [T_('tonum', IN0), wrap_num(rnd, T_('tonum', IN0)), iff(T_('P:n_isNaN', T_('tonum', IN0)), N(0), T_('tonum', IN0))])
    if c == 43: return ['str'], 'bool', pick(rnd, [T_('P:n_isFinite', T_('tonum', IN0)), T_('not', T_('P:n_isNaN', T_('tonum', IN0))), T_('P:n_isInteger', T_('tonum', IN0))])
    if c == 44: return [ANYKEY], 'num', pick(rnd, [T_('tonumU', IN0), wrap_num(rnd, T_('tonumU', IN0)), iff(T_('P:n_isNaN', T_('tonumU', IN0)), N(-1), T_('tonumU', IN0))])
    if c == 45: return [ANYKEY], 'str', pick(rnd, [T_('tostrU', IN0), cat(S(pick(rnd, ['<', '(', '#'])), cat(T_('tostrU', IN0), S(pick(rnd, ['>', ')', ''])))) ])
    if c == 46: return ['num', 'num'], 'str', T_('P:s_padStart', T_('tostr', IN0), IN1, S(pick(rnd, ['0', ' ', '-'])))
    if c == 47: return ['str', 'num'], 'str', pick(rnd, [T_('P:s_padEnd', IN0, IN1, S(pick(rnd, [' ', '.', '0']))), T_('P:s_repeat', IN0, IN1), cat(IN0, T_('P:s_repeat', S(pick(rnd, ['0', '-', '*'])), sub(IN1, len_(IN0))))])
    if c == 48: return ['num'], 'str', pick(rnd, [cat(T_('tostr', IN0), S(pick(rnd, ['px', '%', ' ms']))), cat(S('#'), T_('tostr', IN0)), T_('tostr', T_('P:m_abs', IN0))])
    # ---------------- Map / Set values
    if c == 49: return ['map', 'str'], ANYKEY, pick(rnd, [T_('mget', IN0, IN1), iff(T_('mhas', IN0, IN1), T_('mget', IN0, IN1), T_('up:null', T_('NULLV')))])
    if c == 50: return ['map', 'set'], 'num', add(T_('msize', IN0), T_('ssize', IN1)) if rnd.random() < 0.5 else T_('msize', IN0)
    return ['set', 'num'], 'bool', pick(rnd, [T_('shasn', IN0, IN1), T_('not', T_('shasn', IN0, IN1)), T_('shas', IN0, T_('tostr', IN1))])

NUMS = ['0', '1', '2', '3', '-1', '10', '5', '4', '100', '7', '8', '0.5', '20']
def tweak(rnd, t):
    """random variants of a template: other small numbers / characters, + - * swapped, lt <-> le (types stay legal)"""
    tok, kids = t
    if tok.startswith('N:') and rnd.random() < 0.35: tok = 'N:' + pick(rnd, NUMS)
    elif tok.startswith('S:') and len(tok) == 3 and rnd.random() < 0.35: tok = 'S:' + pick(rnd, CH + SEP[:3])
    elif tok in ('add', 'sub', 'mul') and rnd.random() < 0.2: tok = pick(rnd, ['add', 'sub', 'mul'])
    elif tok in ('lt:num', 'le:num') and rnd.random() < 0.3: tok = pick(rnd, ['lt:num', 'le:num'])
    elif tok == 'eq:num' and rnd.random() < 0.1: tok = 'lt:num'
    return (tok, [tweak(rnd, k) for k in kids])

import os
EXTRA_MODE = bool(os.environ.get('TMPL_EXTRA'))
def tmpl_extra(rnd):
    c = rnd.randrange(8)
    if c == 0: return [ANYKEY], 'bool', T_(pick(rnd, ['P:n_isInteger', 'P:n_isFinite']), T_('tonumU', IN0))
    if c == 1: return [ANYKEY], 'bool', T_('not', T_('P:n_isNaN', T_('tonumU', IN0)))
    if c == 2: return ['bool', ANYKEY], ANYKEY, iff(eqs(S('a'), S('a')) if False else T_('not', IN0), T_('up:num', T_('tonumU', IN1)), T_('up:str', T_('tostrU', IN1))) if rnd.random() < 0.5 else iff(IN0, T_('up:num', T_('tonumU', IN1)), T_('up:str', T_('tostrU', IN1)))
    if c == 3: return ['str', 'num'], 'str', iff(eqs(sat(IN0, N(0)), S('-')), cat(S('-'), T_('P:s_padStart', T_('slice', IN0, N(1), len_(IN0)), sub(IN1, N(1)), S('0'))), T_('P:s_padStart', IN0, IN1, S('0')))
    if c == 4: return [ANYKEY], 'str', T_('tostrU', IN0)
    if c == 5: return ['str'], 'bool', pick(rnd, [T_('P:n_isInteger', T_('tonum', IN0)), T_('P:n_isFinite', T_('tonum', IN0))])
    if c == 6: return ['num', 'num'], 'str', cat(T_('tostr', IN0), cat(S(pick(rnd, SEP)), T_('tostr', IN1)))
    return ['str'], 'bool', T_('not', eqs(T_('P:s_trim', IN0), S('')))
