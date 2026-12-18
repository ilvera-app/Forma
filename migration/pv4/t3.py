import time
from sem import *
p = Const('p', JV)
s = JV.s(p)
def T(label, *cs):
    t=time.time(); sol = Solver(); sol.set('timeout', 5000); sol.add(*cs); r=sol.check(); print(label, r, round(time.time()-t,2))
L = Length(s)
nA = fpRealToFP(RNE_, ToReal(L), F64)
T('A real->fp: len>0', JV.is_str(p), fpGT(nA, ZERO))
T('A pos>=0', JV.is_str(p), fpGEQ(fpSub(RNE_, nA, ONE), ZERO))
# index back via ToInt(fpToReal)
pos = fpSub(RNE_, nA, ONE)
fin = ToInt(fpToReal(pos))
T('A idx', JV.is_str(p), fin>=0, fin<L)
T('A idx + code', JV.is_str(p), L>0, fpEQ(fpToFPUnsigned(RNE_, ZeroExt(16, s[fin]), F64), dbl(32.0)))
# B: bounded Int2BV
nB = fpToFP(RNE_, Int2BV(L, 32), F64)
T('B len>0', JV.is_str(p), L>=0, L<65536, fpGT(nB, ZERO))
T('B pos>=0', JV.is_str(p), L>=0, L<65536, fpGEQ(fpSub(RNE_, nB, ONE), ZERO))
finB = BV2Int(fpToSBV(RTZ_, fpSub(RNE_, nB, ONE), BitVecSort(32)), True)
T('B idx', JV.is_str(p), L>=0, L<65536, finB>=0, finB<L)
