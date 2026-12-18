"""Execute a single bounded Python unit test in a disposable CPython/WASI instance."""
from inputs import RAW
import wasmtime as w
import ast, re
from collections import Counter

ALLOWED={'code','collections','csv','datetime','math','heapq','functools','itertools','queue','copy','time',
         'typing','__future__','statistics','string','re','bisect','random','operator','decimal','fractions',
         'enum','dataclasses','unittest','abc','numbers'}


def unsupported(source):
    try:
        tree=ast.parse(source)
    except (ValueError,SyntaxError):return ['syntax']
    deps=set()
    for node in ast.walk(tree):
        if isinstance(node,ast.Import):
            deps.update(x.name.split('.')[0] for x in node.names)
        if isinstance(node,ast.ImportFrom):
            deps.add((node.module or '').split('.')[0])
        if isinstance(node,ast.Call) and isinstance(node.func,ast.Name):
            if node.func.id in ('exec','eval','open','__import__','breakpoint','input','compile'):
                deps.add('unsupported_call')
    return sorted(deps-ALLOWED)


class Guest:
    def __init__(self):
        cfg=w.Config()
        cfg.consume_fuel=True
        cfg.parallel_compilation=True
        self.engine=w.Engine(cfg)
        self.linker=w.Linker(self.engine)
        self.linker.define_wasi()
        self.module=w.Module.from_file(self.engine,str(RAW/'runtime/python.wasm'))

    def check(self,code,setup,test,verbose=False):
        if unsupported(code) or unsupported(setup) or unsupported(test):
            raise ValueError('unsupported computation')
        # No host eval. Every statement below is passed as inert argv text to CPython/WASI.
        program=f"""
import sys, types
mod=types.ModuleType('code')
sys.modules['code']=mod
try:
    exec({code!r},mod.__dict__)
    scope={{}}
    exec({setup!r},scope)
    exec({test!r},scope)
except (ImportError,FileNotFoundError,PermissionError,MemoryError,RecursionError) as err:
    print('RESULT=unsupported',type(err).__name__)
except BaseException as err:
    print('RESULT=fail',type(err).__name__)
else:
    print('RESULT=pass')
"""
        stdout=bytearray()
        stderr=bytearray()
        def add(data,buf):
            buf.extend(data[:max(0,4096-len(buf))])
            return len(data)
        wasi=w.WasiConfig()
        wasi.preopen_dir(str(RAW/'runtime/lib'),'/lib',fs_mutable=False)
        wasi.argv=['python','-B','-S','-c',program]
        wasi.env=[('PYTHONHOME','/'),('PYTHONHASHSEED','9392'),('PYTHONPATH','/lib/python3.12')]
        wasi.stdout_custom=lambda x:add(x,stdout)
        wasi.stderr_custom=lambda x:add(x,stderr)
        with w.Store(self.engine) as store:
            store.set_wasi(wasi)
            store.set_limits(memory_size=96*1024*1024,instances=1)
            store.set_fuel(1500000000)
            try:
                instance=self.linker.instantiate(store,self.module)
                instance.exports(store)['_start'](store)
            except w.ExitTrap as exc:
                if exc.code!=0:
                    if verbose:print(bytes(stderr)[:500])
                    return 'unsupported'
            except w.Trap:
                return 'limit'
            if verbose:print(bytes(stdout)[:150],bytes(stderr)[:490],1500000000-store.get_fuel())
        marks=re.findall(rb'^RESULT=(pass|fail|unsupported)\b',stdout,re.M)
        if len(marks)!=1:return 'unsupported'
        return marks[0].decode('ascii')


if __name__=='__main__':
    g=Guest()
    for target in (4,5):
        result=g.check('def twice(n): return n*2','from code import twice',f'assert twice(2)=={target}',True)
        assert result==('pass' if target==4 else 'fail'),result
    print('Both controls passed')
