"""Host boundary. The learner receives a single function from a byte string to one bit."""
from pathlib import Path
import codecs,sys,sysconfig,platform,hashlib,time,json,importlib,os
D=Path(__file__).resolve().parent
RAW=D/'raw';RAW.mkdir(exist_ok=True)
DEV=('ascii','shift_jis','utf-16-le')
HELD=('utf-8','utf-8-sig','utf-16-be','latin-1','cp1252','cp932','cp950','big5','gb2312','gb18030','euc_jp','euc_kr','johab')
LIMIT=('utf-7',)
CHARS=tuple(bytes([i]) for i in range(256))
def require(x,why):
    if not x:raise ValueError(why)
def sha(f):
    with Path(f).open('rb') as inp:return hashlib.file_digest(inp,'sha256').hexdigest()
def load(p):return json.loads(Path(p).read_bytes())
def put(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    raw=json.dumps(x,sort_keys=True,allow_nan=False,ensure_ascii=True,separators=(',',':')).encode('ascii')
    if p.exists():require(p.read_bytes()==raw,'would overwrite '+p.name)
    else:
        temp=p.with_suffix('.partial')
        temp.write_bytes(raw)
        temp.replace(p)
def fingerprint(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,allow_nan=False,ensure_ascii=True,separators=(',',':')).encode('ascii')).hexdigest()
def versions():
    names=DEV+HELD+LIMIT
    libraries={}
    factories={}
    for name in names:
        factory=codecs.getincrementaldecoder(name)
        module=importlib.import_module(factory.__module__)
        factories[name]=dict(module=module.__name__,factory=factory.__qualname__,path=Path(module.__file__).name)
        libraries[Path(module.__file__).name]=sha(module.__file__)
    for name,module in tuple(sys.modules.items()):
        if not (name.startswith('_codecs') or name=='_multibytecodec' or name=='codecs'):continue
        f=getattr(module,'__file__',None)
        if f:libraries[name]=sha(f)
    libraries['executable']=sha(sys.executable)
    if os.name=='nt':
        binary=Path(sys.base_prefix)/('python'+str(sys.version_info.major)+str(sys.version_info.minor)+'.dll')
        libraries['core']=sha(binary)
    return dict(python=sys.version,platform=platform.system(),machine=platform.machine(),
                factories=factories,dependencies=libraries)
def membership(name):
    if name not in DEV+HELD+LIMIT:raise ValueError('unknown subject')
    factory=codecs.getincrementaldecoder(name)
    def ask(value):
        if type(value)is not bytes:raise TypeError('expected bytes')
        stream=factory('strict')
        try:
            for i in value:stream.decode(CHARS[i],False)
            stream.decode(b'',True)
        except UnicodeError:return False
        return True
    return ask
def original(name,value):
    try:value.decode(name,'strict')
    except UnicodeError:return False
    return True
