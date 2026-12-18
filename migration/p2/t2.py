import time
from sem import *
s = Const('s', SEQ); i = Const('i', F64)
def timeit(label, f):
    t=time.time(); r=f(); print(label, r, round(time.time()-t,2))
# variant A: real based
def A():
    inf, fin, neg = fin_int(i)
    sol = Solver(); sol.add(Not(inf), fin >= 0, fin < Length(s), fpIsNaN(s_code_at(s, i)))
    return sol.check()
timeit('real', A)
def B():
    t = fpRoundToIntegral(RTZ_, If(fpIsNaN(i), ZERO, i))
    big = Or(fpIsInf(t), fpGEQ(fpAbs(t), dbl(2.0**53)))
    fin = BV2Int(fpToSBV(RTZ_, If(big, ZERO, t), BitVecSort(64)), True)
    sol = Solver(); sol.add(Not(big), fin >= 0, fin < Length(s), Length(s)==3)
    return sol.check()
timeit('bv', B)
