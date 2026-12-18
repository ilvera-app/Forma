"""CPython WASI execution. The guest sees inert strings and the read-only Python standard library only."""
import ast,sys,time,json,re
from forma.targets import runtime,guest,INTERPRETER,INTERPRETER_SHA
from forma.paths import *
from .project import modules,roots

STDLIB={"re","math","collections","functools","itertools","datetime","operator","string","io","decimal","enum",
        "typing","dataclasses","copy","textwrap","json","html","fractions","warnings","unicodedata","pathlib",
        "statistics","types","time","inspect","random","sys","calendar","contextlib","codecs"}
FORBIDDEN={"exec","eval","open","compile","__import__","setattr","getattr","delattr","input","globals","locals","vars",
           "exit","quit","help","breakpoint","memoryview","load_module","system","popen","subprocess","os","socket","requests",
           "write_text","write_bytes","unlink","mkdir","rmdir","remove","spawn","fork","connect","urlopen","import_module",
           "read_text","read_bytes","settrace","setprofile","files","environ","atexit","stdout","stderr","stdin"}


def validate(setup,expression,available):
    require(len(setup)<6500 and len(expression)<3200,"Program too large")
    mode=ast.parse(setup)
    pred=ast.parse(expression,mode="eval")
    require(all(isinstance(n,(ast.Assign,ast.Expr,ast.Import,ast.ImportFrom,ast.AnnAssign,ast.ClassDef,ast.FunctionDef))
                for n in mode.body),"Unsupported setup")
    imports=set()
    for tree in (mode,pred):
        require(len(list(ast.walk(tree)))<750,"Too complex")
        for n in ast.walk(tree):
            require(not isinstance(n,(ast.While,ast.Global,ast.Nonlocal,ast.AsyncFunctionDef,ast.Await,ast.YieldFrom,
                ast.Try,ast.Delete,ast.With,ast.Raise,ast.Assert,ast.For)),"Unexpected control")
            if isinstance(n,ast.ImportFrom):
                require(not n.level and n.module,"Relative import")
                imports.add(n.module.split(".")[0])
            if isinstance(n,ast.Import):
                imports.update(a.name.split(".")[0]for a in n.names)
            if isinstance(n,ast.alias):require(n.name!="*"and not n.name.startswith("_"),"Non-public import")
            if isinstance(n,(ast.Name,ast.Attribute)):
                v=n.id if isinstance(n,ast.Name)else n.attr
                require(v not in FORBIDDEN and not v.startswith("__"),"Unavailable name")
                if isinstance(n,ast.Attribute):require(isinstance(n.ctx,ast.Load),"Attribute mutation")
    require(imports<=available|STDLIB and imports&available,"Missing project import")
    return imports&available


PROGRAM=r"""
import sys,json,types,importlib.util,contextlib,io,traceback,random,warnings
warnings.simplefilter('ignore')
random.seed(43271)
sources,plans=json.loads(PAYLOAD)
hit=set()
class Loader:
    def find_spec(self,name,path=None,target=None):
        if name in sources:return importlib.util.spec_from_loader(name,self,is_package=sources[name][1])
    def create_module(self,spec):return None
    def exec_module(self,mod):
        filename,package,body=sources[mod.__name__]
        mod.__file__='/repo/'+filename
        if package:mod.__path__=[mod.__file__.rsplit('/',1)[0]]
        exec(compile(body,mod.__file__,'exec'),mod.__dict__)
sys.meta_path.insert(0,Loader())
def profile(frame,event,arg):
    if event=='call':
        f=frame.f_code
        if f.co_filename.startswith('/repo/')and f.co_name!='<module>'and len(hit)<80:
            hit.add((f.co_filename[6:],f.co_name))
def outcome(setup,expr):
    scope={'__name__':'client'}
    phase='setup'
    hit.clear()
    buf=io.StringIO()
    try:
        with contextlib.redirect_stdout(buf),contextlib.redirect_stderr(io.StringIO()):
            exec(compile(setup,'<setup>','exec'),scope)
            phase='observe'
            hit.clear()
            sys.setprofile(profile)
            try:y=eval(compile(expr,'<observation>','eval'),scope)
            finally:sys.setprofile(None)
            phase='encode'
            desc=repr(y)[:3500]
            text=str(y)[:3500]
            try:
                wire=json.dumps(y,allow_nan=False,sort_keys=True)
                if len(wire)>3500:wire=None
            except Exception:wire=None
            return dict(phase='value',kind=type(y).__name__,literal=wire,display=text,representation=desc,
                        stdout=buf.getvalue()[:3500],hit=sorted(hit))
    except BaseException as ex:
        sys.setprofile(None)
        return dict(phase=phase,error=type(ex).__name__,message=str(ex)[:250],hit=sorted(hit))
out=[outcome(a,b) for a,b in plans]
print('INTENT_RESULT '+json.dumps(out,ensure_ascii=True,allow_nan=False))
"""


def run(files,probes,fuel=12000000000):
    paths=modules(files)
    names=roots(paths)
    imports=set()
    for p in probes:imports.update(validate(p["setup"],p["expr"],names))
    source={k:[path,package,files[path]]for k,(path,package)in paths.items()if k.split(".")[0]in imports}
    payload=canonical([source,[[p["setup"],p["expr"]]for p in probes]]).decode()
    if len(payload)>5500000:return [],"large source"
    code=PROGRAM.replace("PAYLOAD",repr(payload))
    runtime0=guest()
    w=runtime()
    out,err=bytearray(),bytearray()
    def append(data,buf,limit):
        buf.extend(data[:max(0,limit-len(buf))])
        return len(data)
    wasi=w.WasiConfig()
    wasi.preopen_dir(str(INTERPRETER/"lib"),"/lib",fs_mutable=False)
    wasi.argv=["python","-B","-S","-c",code]
    wasi.env=[("PYTHONHOME","/"),("PYTHONHASHSEED","9392"),("PYTHONPATH","/lib/python3.12")]
    wasi.stdout_custom=lambda x:append(x,out,2**20)
    wasi.stderr_custom=lambda x:append(x,err,2048)
    with w.Store(runtime0.engine)as store:
        store.set_wasi(wasi)
        store.set_limits(memory_size=192*1024*1024,instances=1)
        store.set_fuel(fuel)
        try:
            inst=runtime0.linker.instantiate(store,runtime0.module)
            inst.exports(store)["_start"](store)
        except w.ExitTrap as exc:
            if exc.code!=0:return [],"guest exit "+bytes(err)[-150:].decode(errors="replace")
        except w.Trap:return [],"limit"
    try:
        result=json.loads(bytes(out).split(b"INTENT_RESULT ")[-1])
        require(len(result)==len(probes),"Result count")
        return result,"ok"
    except (ValueError,TypeError):return [],"bad result"
