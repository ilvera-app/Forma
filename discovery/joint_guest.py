"""Run public examples or sealed tests in separate WASI instances.
Only the owner passes private tests after the predictions are sealed."""
import ast,json,textwrap
from forma.targets import guest,runtime,INTERPRETER
from forma.paths import require

PROGRAM=r'''
import sys,json,random
def evaluate(code):
    g={}
    ins=[]
    bits=[]
    groups=[]
    calls=0
    def trace(f,e,a):
        nonlocal calls
        if f.f_code.co_filename!="<candidate>":return None
        calls+=1
        if calls>18000:raise TimeoutError()
        return trace
    def note(v):
        bits.append(int(bool(v)))
        groups.append(ins[:])
        ins.clear()
    try:
        random.seed(421)
        exec(compile(code,"<candidate>","exec"),g)
        original=g[NAME]
        def observe(*a,**kw):
            ins.append(repr((a,kw))[:500])
            return original(*a,**kw)
        g[NAME]=observe
        g["_note"]=note
        sys.settrace(trace)
        exec(SUITE,g)
        sys.settrace(None)
        return [bits,groups,True]
    except BaseException:
        sys.settrace(None)
        note(False)
        return [bits,groups,False]
print("WITNESS"+json.dumps([evaluate(c) for c in PROGRAMS]))
'''
class Assertions(ast.NodeTransformer):
    def visit_Assert(self,n):
        return ast.Expr(ast.Call(ast.Name("_note",ast.Load()),[n.test],[]))

def suite(source,entry):
    tree=ast.parse(textwrap.dedent(source))
    if not any(isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)and
               getattr(n.value.func,"id","")=="check"for n in tree.body):
        require(any(isinstance(n,ast.FunctionDef)and n.name=="check"for n in tree.body),"no check")
        tree.body+=ast.parse(f"check({entry})").body
    return ast.unparse(ast.fix_missing_locations(Assertions().visit(tree)))
def restricted(raw):
    env=guest()
    w=runtime()
    out,err=bytearray(),bytearray()
    def append(b,stream):
        stream.extend(b[:max(0,6000000-len(stream))])
        return len(b)
    wasi=w.WasiConfig()
    wasi.preopen_dir(str(INTERPRETER/"lib"),"/lib",fs_mutable=False)
    wasi.argv=["python","-B","-S","-c",raw]
    wasi.env=[("PYTHONHOME","/"),("PYTHONHASHSEED","9392"),("PYTHONPATH","/lib/python3.12")]
    wasi.stdout_custom=lambda x:append(x,out)
    wasi.stderr_custom=lambda x:append(x,err)
    with w.Store(env.engine)as store:
        store.set_wasi(wasi)
        store.set_limits(memory_size=128*1024*1024,instances=1)
        store.set_fuel(12000000000)
        try:
            inst=env.linker.instantiate(store,env.module)
            inst.exports(store)["_start"](store)
        except w.ExitTrap as exc:
            if exc.code!=0:return None
        except w.Trap:return None
    return bytes(out)

def test_many(sources,tests,entry):
    if not sources:return []
    try:script=suite(tests,entry)
    except (ValueError,SyntaxError):return [None]*len(sources)
    raw="NAME="+repr(entry)+"\nSUITE="+repr(script)+"\nPROGRAMS="+repr(sources)+"\n"+PROGRAM
    out=restricted(raw)
    if out is not None:
        try:
            values=json.loads(out.split(b"WITNESS")[-1])
            if len(values)==len(sources):return values
        except ValueError:pass
    if len(sources)==1:return [None]
    n=len(sources)//2
    return test_many(sources[:n],tests,entry)+test_many(sources[n:],tests,entry)
def passed(result):
    return bool(result and result[2]and result[0]and all(result[0]))
