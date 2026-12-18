"""PV2 lemmas: each printed-Rust helper (as transcribed in rust2.py) == the JS-semantics function of sem.py, proven by z3 for ALL inputs.
usage: python lemmas.py [name ...]   -> data/lemmas.json {name: {'status', 'secs'}}"""
import lowprio, sys, json, time, os
from sem import *
import rust2
from rust2 import *
x, y = Const('x', F64), Const('y', F64)
s = Const('s', SEQ); n = Int('n'); a, b = Const('a', F64), Const('b', F64)
L = {}


def lem(name):
    def d(f): L[name] = f; return f
    return d


@lem('js_min')
def _(): return nsame(r_js_min(x, y), js_min(x, y))
@lem('js_max')
def _(): return nsame(r_js_max(x, y), js_max(x, y))
@lem('js_sign')
def _(): return nsame(r_js_sign(x), js_sign(x))
@lem('to_int_or_inf')
def _(): return nsame(r_to_int_or_inf(x), to_int_or_inf(x))
@lem('js_round')
def _(): return nsame(r_js_round(x), js_round(x))
@lem('s_code_at')
def _(): return nsame(r_s_code_at(s, x), s_code_at(s, x))
@lem('s_char_at')
def _(): return r_s_char_at(s, x) == s_char_at(s, x)
@lem('clamp_idx')
def _(): return r_clamp_idx(x, n) == clamp_idx_i(x, n)
@lem('rel_idx')
def _(): return r_rel_idx(x, n) == rel_idx_i(x, n)
@lem('s_slice')
def _(): return r_s_slice(s, a, b) == s_slice(s, a, b, None)
@lem('s_slice1')
def _(): return r_s_slice(s, a, None) == s_slice(s, a, None, None)
@lem('s_substring')
def _(): return r_s_substring(s, a, b) == s_substring(s, a, b, None)
@lem('s_substring1')
def _(): return r_s_substring(s, a, None) == s_substring(s, a, None, None)


def s_char_at_spec(s, i):
    ok, fin = rust_in_range(s, i)
    return If(ok, SubSeq(s, fin, 1), Empty(SEQ))


def rust_in_range(s, i):
    from sem import _in_range
    return _in_range(i, Length(s))


if __name__ == '__main__':
    names = sys.argv[1:] or list(L)
    path = 'data/lemmas.json'
    res = json.load(open(path)) if os.path.exists(path) else {}
    for nm in names:
        goal = L[nm]()
        sv = Solver(); sv.set('timeout', int(os.environ.get('LEMMA_MS', '120000')))
        sv.add(Length(s) < 2 ** 32); sv.add(n >= 0); sv.add(n < 2 ** 32)
        if nm.startswith('clamp') or nm.startswith('rel'): pass
        sv.add(Not(goal)); t = time.time(); r = sv.check()
        res[nm] = {'status': ('proven' if r == unsat else ('REFUTED' if r == sat else 'unknown')), 'secs': round(time.time() - t, 1)}
        print(nm, res[nm], flush=True)
        json.dump(res, open(path, 'w'), indent=1)
