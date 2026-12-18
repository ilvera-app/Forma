"""Execute real Python from memory in a read-only WASI guest. No repository checkout."""
from .field_intake import *
from intent_core.guest import PROGRAM,validate,modules,roots,guest,runtime,INTERPRETER
import zipfile,functools,ast

@functools.lru_cache(maxsize=1)
def deps():
    out={}
    for file in sorted((BASE/"wheels").glob("*.whl")):
        if file.name.startswith("inflect-"):continue
        with zipfile.ZipFile(file)as z:
            for name in z.namelist():
                if not name.endswith(".py") or any(x.startswith("test")for x in name.split("/")):continue
                try:s=z.read(name).decode("utf8")
                except UnicodeError:continue
                out[name]=s
    out.setdefault("jaraco/__init__.py","")
    return out

def bundle(files,names):
    available=modules(files)
    source={k:[path,package,files[path]]for k,(path,package)in available.items()if k.split(".")[0]in names}
    pool=deps()
    other=modules(pool)
    for path in pool:
        parts=path[:-3].split("/")
        if not all(x.isidentifier()for x in parts):continue
        package=parts[-1]=="__init__"
        if package:parts.pop()
        if parts:other.setdefault(".".join(parts),(path,package))
    import re
    included=set(names)
    batch=list(source.values())
    while batch:
        refs={m for _,_,s in batch for m in re.findall(r"(?m)^\s*(?:from|import)\s+([A-Za-z_]\w*)",s)}-included
        included.update(refs)
        batch=[]
        for k,(path,package)in other.items():
            if k.split(".")[0]in refs and k.split(".")[0]not in roots(available):
                source[k]=["@dep/"+path,package,pool[path]]
                batch.append(source[k])
    return source

TRACK=r"""
lines=[]
def trace(frame,event,arg):
    if event=='line':
        fn=frame.f_code.co_filename
        if fn.startswith('/repo/')and not fn.startswith('/repo/@dep/')and len(lines)<4000:
            lines.append([fn[6:],frame.f_lineno])
    return trace
def trial():
    results=[]
    for setup,expr in plans:
        lines.clear()
        if TRACK_ON:pass
        try:r=outcome(setup,expr)
        finally:sys.settrace(None)
        r['hit']=[pair for pair in r['hit']if not pair[0].startswith('@dep/')]
        r['lines']=lines[-250:]if TRACK_ON else []
        results.append(r)
    return results
saved={k:v[2]for k,v in sources.items()if not v[0].startswith('@dep/')}
out=[]
for change in changes:
    for name in saved:sys.modules.pop(name,None)
    if change:
        name,lo,hi,replacement=change
        s=saved[name]
        sources[name][2]=s[:lo]+replacement+s[hi:]
    out.append(trial())
    if change:sources[name][2]=saved[name]
print('INTENT_RESULT '+json.dumps(out,ensure_ascii=True,allow_nan=False))
"""

def execute(files,plans,changes=(None,),track=False):
    if not plans:return []
    available=modules(files)
    names=roots(available)
    used=set()
    for p in plans:used.update(validate(p["setup"],p["expr"],names))
    source=bundle(files,used)
    by_path={row[0]:name for name,row in source.items()}
    patches=[]
    for change in changes:
        if change is None:patches.append(None);continue
        path,lo,hi,replacement=change
        require(path in by_path and not path.startswith("@")and 0<=lo<=hi<=len(files[path]),"bad patch")
        patches.append([by_path[path],lo,hi,replacement])
    payload=canonical([source,[[p["setup"],p["expr"]]for p in plans],patches]).decode()
    if len(payload)>9000000:return []
    src=PROGRAM.split("out=[outcome(")[0].replace("sources,plans=","sources,plans,changes=")
    if track:src=src.replace("sys.setprofile(profile)","sys.setprofile(profile);sys.settrace(trace)")
    code=src.replace("PAYLOAD",repr(payload))+TRACK.replace("TRACK_ON",str(track))
    env=guest()
    w=runtime()
    out,err=bytearray(),bytearray()
    def append(b,stream):
        stream.extend(b[:max(0,6000000-len(stream))])
        return len(b)
    wasi=w.WasiConfig()
    wasi.preopen_dir(str(INTERPRETER/"lib"),"/lib",fs_mutable=False)
    wasi.argv=["python","-B","-S","-c",code]
    wasi.env=[("PYTHONHOME","/"),("PYTHONHASHSEED","9392"),("PYTHONPATH","/lib/python3.12")]
    wasi.stdout_custom=lambda x:append(x,out)
    wasi.stderr_custom=lambda x:append(x,err)
    with w.Store(env.engine)as store:
        store.set_wasi(wasi)
        store.set_limits(memory_size=224*1024*1024,instances=1)
        store.set_fuel(32000000000+min(len(changes),20)*3500000000)
        try:
            inst=env.linker.instantiate(store,env.module)
            inst.exports(store)["_start"](store)
        except w.ExitTrap as exc:
            if exc.code!=0:return []
        except w.Trap:return []
    try:
        replies=json.loads(bytes(out).split(b"INTENT_RESULT ")[-1])
        require(len(replies)==len(changes)and all(len(t)==len(plans)for t in replies),"bad batch")
        return replies
    except Exception:return []
