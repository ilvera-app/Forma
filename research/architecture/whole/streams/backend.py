"""Lower a verified or provisional stream graph to C and test its transition function."""
from interfaces import *
from machine import Machine
from pathlib import Path
import tempfile,subprocess,shutil,ctypes
from collections import Counter
import random,itertools

def array(values):
    return '{'+','.join(str(int(x))for x in values)+'}'
def emit(m):
    if not isinstance(m,Machine) or not 1<=len(m)<=256:raise ValueError('state width')
    groups=m.classes
    steps=['    '+array(row[k]for k in m.samples)for row in m.transition]
    constants=[len(set(t))==1 and t[0]==i for i,t in enumerate(m.transition)]
    code="""/* Numeric transition program. The table is a learned artifact. */
#include <stddef.h>
#include <stdint.h>
#ifdef _WIN32
# define API __declspec(dllexport)
#else
# define API
#endif
enum { STATES=COUNT_STATES, CLASSES=COUNT_CLASSES };
static const uint8_t letter[256] = ALPHABET_VALUES;
static const uint8_t final[STATES] = ACCEPTING;
static const uint8_t fixed[STATES] = FIXED_STATES;
static const uint8_t next_state[STATES][CLASSES] = {
TRANSITIONS
};
API unsigned state_count(void) { return STATES; }
API unsigned outcome(unsigned s) { return s<STATES ? final[s] : 256u; }
static uint8_t run(uint8_t q,const uint8_t *p,size_t n) {
    for (size_t j=0; j<n; ++j) q = next_state[q][letter[p[j]]];
    return q;
}
API unsigned advance(unsigned state,const uint8_t *p,size_t len) {
    if (state>=STATES || (len && !p)) return 256;
    return run((uint8_t)state,p,len);
}
API unsigned complete(const uint8_t *p,size_t len) {
    if (len && !p) return 256;
    return final[run(0,p,len)];
}
/* For a given block and every possible entry, fold a short prefix. Entry
   paths that have met can reuse the same result for the entire suffix. */
API unsigned transform(const uint8_t *p,size_t len,uint8_t *out,size_t cap) {
    if ((len && !p) || !out || cap<STATES) return 0;
    uint8_t known[STATES] = {0};
    uint8_t suffix[STATES] = {0};
    const size_t head = len<8 ? len : 8;
    for (unsigned j=0; j<STATES; ++j) {
        const uint8_t s = run((uint8_t)j,p,head);
        if (!known[s]) {
            suffix[s] = fixed[s] || len==head ? s : run(s,p+head,len-head);
            known[s] = 1;
        }
        out[j] = suffix[s];
    }
    return STATES;
}
"""
    replace={'COUNT_STATES':str(len(m)),'COUNT_CLASSES':str(len(m.samples)),'ACCEPTING':array(m.accepting),
             'FIXED_STATES':array(constants),'ALPHABET_VALUES':array(groups),'TRANSITIONS':',\n'.join(steps)}
    for k,v in replace.items():code=code.replace(k,v)
    return code.encode('ascii')

GCC_FLAGS=('-std=c17','-Wall','-Wextra','-Werror','-pedantic','-O3','-shared','-fno-ident','-static-libgcc',
           '-Wl,--no-insert-timestamp')if os.name=='nt'else('-std=c17','-Wall','-Wextra','-Werror','-pedantic','-O3','-shared','-fPIC')

def compiler():
    gcc=shutil.which('gcc')
    if not gcc:raise OSError('C compiler unavailable')
    return dict(binary=sha(gcc),version=subprocess.check_output([gcc,'--version']).decode('utf-8',errors='replace').splitlines()[0],
                options=list(GCC_FLAGS),implementation=sha(D/'backend.py'),graph=sha(D/'machine.py'))

def build(m):
    text=emit(m)
    name=hashlib.sha256(text).hexdigest()
    directory=D/'generated'
    directory.mkdir(exist_ok=True)
    file=directory/('stream_'+name[:16]+'.c')
    if not file.exists():
        with file.open('xb')as handle:handle.write(text)
    require(file.read_bytes()==text,'source changed')
    key=fingerprint(compiler())[:12]
    compiled=RAW/(name+'-'+key+('.dll'if os.name=='nt'else '.so'))
    info=RAW/(name+'-'+key+'-build.json')
    if not info.exists():
        with tempfile.TemporaryDirectory(prefix='stream-program-')as tmp:
            root=Path(tmp)
            # Compile only the generated numeric text. No external input text is buildable.
            src=root/'program.c';src.write_bytes(text)
            dll=root/('program'+compiled.suffix)
            t=time.perf_counter()
            p=subprocess.run([shutil.which('gcc'),*GCC_FLAGS,src.name,'-o',dll.name],cwd=root,
                      capture_output=True,timeout=120)
            if p.returncode:raise RuntimeError(p.stderr.decode('utf-8',errors='replace'))
            elapsed=time.perf_counter()-t
            if compiled.exists():require(sha(compiled)==sha(dll),'existing binary mismatch')
            else:
                with compiled.open('xb')as handle:handle.write(dll.read_bytes())
        put(info,dict(binary=sha(compiled),text=name,file=file.name,build=compiler(),seconds=elapsed,
            source_bytes=len(text),binary_bytes=compiled.stat().st_size))
    history=load(info)
    require(history['text']==name and history['build']==compiler()and history['binary']==sha(compiled),'unverified binary')
    return compiled,history

class Native:
    def __init__(self,m):
        path,trace=build(m)
        self.trace=trace
        self.fingerprint=fingerprint(m.export())
        self.model=m
        self.library=lib=ctypes.CDLL(str(path.resolve()))
        U=ctypes.c_uint
        S=ctypes.c_size_t
        B=ctypes.c_char_p
        self.out=ctypes.c_uint8*len(m)
        for k,arg in [('advance',[U,B,S]),('complete',[B,S]),('transform',[B,S,ctypes.POINTER(ctypes.c_uint8),S]),('outcome',[U]),('state_count',[])]:
            fn=getattr(lib,k)
            fn.argtypes=arg;fn.restype=U
        require(lib.state_count()==len(m)and lib.outcome(len(m))==256,'state count')
    def advance(self,data,start=0):
        if type(data)is not bytes or type(start)is not int or not 0<=start<len(self.model):raise ValueError('invalid argument')
        value=self.library.advance(start,data,len(data))
        if value>=len(self.model):raise ValueError('invalid return')
        return value
    def accept(self,data):
        if type(data)is not bytes:raise TypeError('only bytes can enter compiled code')
        v=self.library.complete(data,len(data))
        if v>1:raise ValueError('invalid outcome')
        return bool(v)
    def transform(self,data):
        if type(data)is not bytes:raise TypeError('only byte streams')
        out=self.out()
        n=self.library.transform(data,len(data),out,len(out))
        if n!=len(self.model):raise ValueError('truncated table')
        return bytes(out)
    def verify(self,extra=True):
        m=self.model
        for i,row in enumerate(m.transition):
            require(bool(self.library.outcome(i))==m.accepting[i],'terminal bit')
            for j,q in enumerate(row):
                require(self.advance(CHARS[j],i)==q,'compiled transition changed')
        stats=Counter(transitions=len(m)*256,states=len(m))
        assert self.transform(b'')==bytes(range(len(m)))
        assert self.library.transform(b'',0,self.out(),len(m)-1)==0
        assert self.library.advance(len(m),b'',0)==256
        if not extra:return stats
        rng=random.Random(582742)
        for data in itertools.chain(CHARS,(b'',b'\x00'*32,bytes(range(256))*11),
                    (rng.randbytes(rng.choice((0,1,2,3,7,8,9,10,31,50,128,337,1024)))for i in range(1200))):
            want=bytes(m.advance(data,i)for i in range(len(m)))
            got=self.transform(data)
            assert got==want and self.accept(data)==m.accept(data)and got[0]==self.advance(data)
            p=rng.randint(0,len(data))
            a=self.transform(data[:p]);b=self.transform(data[p:])
            assert bytes(b[i]for i in a)==got
            stats['composition']+=1
        return stats
