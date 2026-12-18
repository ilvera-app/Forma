"""Independent local source text and editable data, with no exposure to assessment answers."""
from fileset import NAMES,SIZES,CHUNK,spans
from interfaces import *
import random

def raw_file(name,size):return RAW/f'fresh-{name}-{size}.bin'
def raw_text():
    public=D.parent/'program'/'raw'
    h=load(D.parent/'program'/'partition.json')['train']['hashes']
    for k in ('train-public.json','train-relations.json'):assert sha(public/k)==h[k]
    records=load(public/'train-relations.json')
    used=sorted({v['table']for v in load(public/'train-public.json')})
    catalog=[]
    n=0
    for table in used:
        item=records[table]
        for row in item['rows']:
            values=[a for a in row if isinstance(a,str)and 1<=len(a)<=180]
            if values:
                msg=' '.join(values)
                catalog.append(msg);n+=len(msg)
        if n>10000000:break
    chosen=('\n'.join(catalog))
    modules=('pathlib.py','argparse.py','enum.py','doctest.py','pydoc.py','email/message.py','unittest/mock.py','asyncio/tasks.py')
    root=Path(sysconfig.get_path('stdlib'))
    code='\n'.join((root/k).read_bytes().decode('utf-8')for k in modules)
    parts=[]
    for j in range(0,len(chosen),2048):
        i=j%len(code)
        parts.append(code[i:i+2048]+'\n'+chosen[j:j+2048])
    data='\n'.join(parts)
    assert len(data)>max(SIZES)
    return data,dict(length=len(data),tables=h['train-relations.json'],used_records=h['train-public.json'],
                     python={v:sha(root/v)for v in modules})
def build():
    raw,origin=raw_text()
    sources={}
    for name in NAMES:
        body=raw.encode(name,'replace');pad=' '.encode(name)
        for size in SIZES:
            p=size
            while not original(name,body[:p]):
                p-=len(pad)
                assert p>=size-10
            src=body[:p]+pad*((size-p)//len(pad))
            assert len(src)==size and original(name,src)
            dest=raw_file(name,size)
            if not dest.exists():dest.write_bytes(src)
            assert dest.read_bytes()==src
            prefix=raw[:len(body[:p].decode(name))]
            assert prefix.encode(name,'replace')==body[:p]
            loss=sum(x!=y for x,y in zip(prefix,body[:p].decode(name),strict=True))
            sources[f'{name}-{size}']=dict(sha=sha(dest),changed_characters=loss,size=len(src),padding=size-p)
    put(D/'revision-inputs.json',dict(records=sources,study=sha(D/'cache.md'),method=sha(D/'revision_inputs.py'),source=origin))
    print('versioned corpora',len(sources),len(raw),flush=True)
def source(name,size):
    rec=load(D/'revision-inputs.json')
    assert rec['method']==sha(D/'revision_inputs.py') and rec['study']==sha(D/'cache.md')
    fp=raw_file(name,size)
    assert rec['records'][f'{name}-{size}']['sha']==sha(fp)
    return tuple(spans(fp.read_bytes()))

def stream(name,parts,m,seed):
    r=random.Random(seed)
    active=list(parts)
    word=' '.encode(name);n=len(word)
    fail=min((p for p,s in zip(m.minimal_words,m.completions)if s is None),key=lambda p:(len(p),p))
    for j in range(64):
        for _ in range(4):
            for attempt in range(1000):
                k=r.randrange(len(parts))
                x=active[k];offset=r.randrange(CHUNK-64)
                i=x.find(word,offset)
                while i!=-1 and i%n:i=x.find(word,i+1)
                if i!=-1:break
            else:raise ValueError('no editable position')
            value=chr(65+r.randrange(26)).encode(name)
            assert len(value)==n
            next_value=x[:i]+value+x[i+n:]
            active[k]=next_value
            yield 'local',k,next_value,True
        if j%2==0:
            yield 'early',0,fail+active[0],False
            yield 'repair',0,active[0],True
        else:
            yield 'late',len(parts)-1,active[-1]+fail,False
            yield 'repair',len(parts)-1,active[-1],True

if __name__=='__main__':build()
