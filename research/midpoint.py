"""Exact scope example. Unsigned, logical shifts, modular 32-bit operations."""
import z3 as z
print('Z3',z.get_version_string())
lo,hi=z.BitVecs('lo hi',32)
# One extra bit is sufficient because the exact sum is at most 2^33-2.
total=z.ZeroExt(1,lo)+z.ZeroExt(1,hi)
spec=z.Extract(31,0,z.LShR(total,1))
wrapped=z.LShR(lo+hi,1)
offset=lo+z.LShR(hi-lo,1)
def check(name,expr,expected,*conditions):
    s=z.SolverFor('QF_BV');s.set(timeout=15000)
    s.add(*conditions,expr!=spec)
    result=s.check()
    print(name,result)
    assert result==expected
    if result==z.sat:
        m=s.model()
        print('lo hi actual expected',*[m.eval(t,model_completion=True).as_long() for t in (lo,hi,expr,spec)])
check('wrapped ordered',wrapped,z.sat,z.ULE(lo,hi))
check('wrapped ordered without overflow',wrapped,z.unsat,z.ULE(lo,hi),z.Extract(32,32,total)==0)
check('offset ordered',offset,z.unsat,z.ULE(lo,hi))
check('offset order removed',offset,z.sat)
check('wrapped fixed witness',wrapped,z.sat,lo==2**31,hi==2**31+2)
check('offset fixed witness',offset,z.sat,lo==2,hi==0)
