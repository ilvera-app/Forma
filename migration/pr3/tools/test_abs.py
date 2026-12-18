"""PR3: random check of e2e/pv_abs.abs_unsat: whenever the abstracted query is unsat, the original must be unsat (never sat)."""
import sys, random
sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/e2e'))
from z3 import *
import pv_abs
S = StringSort() if False else SeqSort(BitVecSort(16))
s, t = Const('s', S), Const('t', S); i, j = Ints('i j')
R = random.Random(7)
def sterm(d):
    c = R.randrange(4) if d > 0 else R.randrange(2)
    if c == 0: return s
    if c == 1: return t
    if c == 2: return SubSeq(sterm(d - 1), iterm(d - 1), iterm(d - 1))
    return Concat(sterm(d - 1), sterm(d - 1))
def iterm(d):
    c = R.randrange(4) if d > 0 else R.randrange(3)
    if c == 0: return i
    if c == 1: return j
    if c == 2: return IntVal(R.randrange(-1, 4))
    return Length(sterm(d - 1)) if R.random() < .7 else iterm(d - 1) + iterm(d - 1)
def bterm(d):
    c = R.randrange(4)
    if c == 0: return iterm(d) <= iterm(d)
    if c == 1: return sterm(d) == sterm(d)
    if c == 2: return Not(bterm(d - 1)) if d > 0 else iterm(0) == iterm(0)
    return And(bterm(d - 1), bterm(d - 1)) if d > 0 else iterm(0) < iterm(0)
n = absu = bad = 0
for k in range(400):
    a = [bterm(2) for _ in range(R.randrange(1, 3))]; g = bterm(2)
    if pv_abs.abs_unsat(a, g, ms=2000):
        absu += 1
        sv = Solver(); sv.set('timeout', 5000); sv.add(*a); sv.add(g); r = sv.check()
        if r == sat: bad += 1; print('UNSOUND', a, g)
    n += 1
print('queries', n, 'abstracted unsat', absu, 'original sat among them (must be 0):', bad)
