"""Only after discovery. Translate the saved definition, not an expected expression."""
from base import *
import z3 as z
def symbolic(e,a,b):
    if e=='a':return a
    if e=='b':return b
    u= symbolic(e[1],a,b);v=symbolic(e[2],a,b)
    if e[0]=='div':
        assert e[2]=='b'
        return z.If(v>0,u/v,(-u)/(-v))
    return {'mul':u*v,'sub':u-v,'add':u+v}[e[0]]
def prove():
    a,b=z.Ints('a b');lib=load('library.json');teacher=load('teacher.json')
    assert all(teacher[s['id']] in ['Add','Sub','Mult','FloorDiv','Mod'] for s in lib)
    for s in lib:
        if s['size']==1:continue
        name=teacher[s['id']];assert name=='Mod'
        e=symbolic(s['body'],a,b)
        for sign,expected in [(b>0,a%b),(b<0,-symbolic(s["body"],-a,-b))]:
            check=z.Solver();check.set(timeout=10000);check.add(sign,e!=expected)
            status=check.check();print(s['body'],sign,status);assert status==z.unsat
        save('verified.json',dict(scope='mathematical integers, b != 0, floor division',body=s['body'],source_hash=sha((D/'library.json').read_bytes()),solver=z.get_version_string(),version=1))
if __name__=='__main__':prove()
