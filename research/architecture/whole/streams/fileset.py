"""Reproducible changing-file measurements made after the learned state programs have been locked."""
from interfaces import *
from rope import spans,CHUNK
from collections import Counter
import itertools,random
NAMES=('utf-8','utf-16-le','shift_jis')
SIZES=(64*1024,1024*1024,8192*1024)
def bfile(k,n):return RAW/f'work-{k}-{n}.bin'
def text():
    base=Path(sysconfig.get_path('stdlib'))
    files=('ast.py','typing.py','tokenize.py','calendar.py','copy.py','locale.py','unittest/case.py','json/decoder.py')
    target=D.parent/'program'
    path=target/'raw'/'train-public.json'
    assert sha(path)==load(target/'partition.json')['train']['hashes']['train-public.json']
    public=load(path)
    questions='\n'.join(r['request']for r in public)
    code='\n'.join((base/f).read_bytes().decode('utf-8')for f in files)
    data=[]
    for i in range(0,len(questions),4096):
        part=i%len(code)
        data+=[code[part:part+4096],questions[i:i+4096]]
    items='\n'.join(data)
    return items,dict(questions=len(public),question_hash=sha(path),python={v:sha(base/v)for v in files},
                      documentation='training questions interleaved with installed Python source, repeated at largest size')
def samples(name,w):
    calls=Counter()
    def sub(err):
        if not isinstance(err,UnicodeEncodeError):raise err
        calls['replaced']+=err.end-err.start
        return '?'*(err.end-err.start),err.end
    codecs.register_error('forma_bench_2026',sub)
    stream=w*(max(SIZES)//len(w)+2)
    raw=stream.encode(name,'forma_bench_2026')
    stats={}
    pad=' '.encode(name)
    for n in SIZES:
        stop=n
        while not original(name,raw[:stop]):
            stop-=len(pad)
            assert stop>=n-8
        data=raw[:stop]+pad*((n-stop)//len(pad))
        assert original(name,data)and len(data)==n
        f=bfile(name,n)
        if f.exists():assert f.read_bytes()==data
        else:f.write_bytes(data)
        # Exact prefix of single input scalars. No source used to train the machine.
        cp=len(raw[:stop].decode(name))
        calls.clear()
        source=stream[:cp]
        assert source.encode(name,'forma_bench_2026')==raw[:stop]
        stats[str(n)]=dict(replaced=calls['replaced'],original_chars=cp,padding=n-stop,
                        bytes=len(data),content=sha(f),non_ascii=sum(ord(c)>127 for c in source))
    return stats

def create():
    w,information=text()
    files={name:samples(name,w)for name in NAMES}
    rec=dict(versions=versions(),code=sha(D/'fileset.py'),files=files,origin=information,
             contract=sha(D/'editing.md'),kernels=sha(D/'compiled.json'))
    put(D/'samples.json',rec)
    print({k:[v['replaced']for v in q.values()]for k,q in files.items()},flush=True)

def pieces(name,size):
    rec=load(D/'samples.json')
    assert rec['code']==sha(D/'fileset.py')and rec['contract']==sha(D/'editing.md')
    assert rec['kernels']==sha(D/'compiled.json')
    f=bfile(name,size)
    assert sha(f)==rec['files'][name][str(size)]['content']
    return spans(f.read_bytes())

def schedule(name,blocks,model):
    stream=random.Random(74151+len(blocks))
    impossible=[w for w,s in zip(model.minimal_words,model.completions) if w is not None and s is None]
    assert impossible
    forbidden=min(impossible,key=lambda z:(len(z),z))
    n=len(blocks)
    # 48 four-step cycles. Every edit and repair is graded separately.
    for i in range(48):
        j=stream.randrange(n)
        x=blocks[j]
        spot=x.find(' '.encode(name))
        assert spot>=0
        y=x[:spot]+'x'.encode(name)+x[spot+len(' '.encode(name)):]
        assert x!=y and len(y)==len(x)
        yield 'local',j,y
        yield 'local_restore',j,x
        if i%4==0:
            k=0
            kind='early'
            v=forbidden+blocks[k]
        elif i%4==1:
            k=stream.randrange(n)
            kind='insert'
            position=stream.randrange(CHUNK)
            v=blocks[k][:position]+stream.randbytes(1+i%3)+blocks[k][position:]
        elif i%4==2:
            k=n-1
            kind='late'
            v=blocks[k][:-len(forbidden)]+forbidden
        else:
            k=stream.randrange(n)
            kind='shorten'
            v=blocks[k][:-1]
        yield kind,k,v
        yield kind+'_restore',k,blocks[k]
if __name__=='__main__':
    assert __debug__
    create()
