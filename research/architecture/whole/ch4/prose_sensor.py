"""Read the displayed text, verify order and extract only textual properties."""
from supply import *
import os,time,csv,html
for variable in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[variable]='1'
os.environ['TOKENIZERS_PARALLELISM']='false'
import numpy as np
from collections import Counter
T=CACHE/'literary'
GIT='mj-storytelling/LiteraryTaste'
REV='5b4d67683c3c83be9346b105e163620881f77b19'
ENC=ROOT.parents[1]/'intent/relations/encoder'
def acquire():
    from releases import github
    T.mkdir(exist_ok=True)
    records=github(T,GIT,REV,lambda k:k in ('annotated_instances.csv','preference_tasks.csv','README.md'))
    put(T/'sources.json',dict(repo=GIT,revision=REV,files=records))
def rows(name):
    p=T/name
    require=load(T/'sources.json')
    assert require['revision']==REV and sha(p)==require['files'][name]['digest']
    with p.open(encoding='utf-8-sig',newline='')as f:yield from csv.DictReader(f)
def norm(s):return re.sub(r'\s+',' ',html.unescape(re.sub(r'<br\s*/?>',' ',s,flags=re.I))).strip()
def material():
    data=list(rows('preference_tasks.csv'))
    data.sort(key=lambda t:int(t['id']))
    assert len(data)==2000 and all(t['id']==str(i) for i,t in enumerate(data))
    assert Counter(int(t['set_id'])for t in data)==dict.fromkeys(range(20),100)
    for t in data:
        visible=re.findall(r'<p [^>]+>(.*?)</p>',t['text'],flags=re.S)
        assert re.findall(r'<h3>(.*?)</h3>',t['text'])==['Text A','Text B']
        assert list(map(norm,visible))==[norm(t['text1']),norm(t['text2'])]
    return data
def measures(s):
    words=re.findall(r"\w+(?:['’-]\w+)*",s)
    n=len(words)
    assert n
    sentences=[v for v in re.split(r'[.!?]+',s)if v.strip()]
    length=np.array([len(w) for w in words])
    frequencies=Counter(w.casefold()for w in words)
    span=[len(x.split())for x in sentences]or [n]
    return np.array([np.log1p(len(s)),np.log1p(n),length.mean(),length.std(),(length>7).mean(),
        len(frequencies)/n,max(frequencies.values())/n,np.mean(span),np.std(span),
        sum(x.isupper()for x in s)/n, sum(x.isdigit()for x in s)/n,
        *[sum(s.count(x)for x in chars)/n for chars in ('.',',','!?',';:',"’'","“”\"",'()[]','–—-','\n')]],dtype='d')
def duplicate_sets(data):
    items={}
    neighbors=[set()for _ in data]
    for i,t in enumerate(data):
        for k in ('text1','text2'):
            tokens=re.findall(r'\w+',t[k].casefold())
            h=min(16,len(tokens))
            assert h
            for b in range(len(tokens)-h+1):
                key=tuple(tokens[b:b+h])
                earlier=items.setdefault(key,set())
                neighbors[i].update(earlier-{i})
                for a in earlier:
                    if a!=i:neighbors[a].add(i)
                earlier.add(i)
    return neighbors
def freeze():
    return dict(design=sha(ROOT/'literary.md'),files=sha(T/'sources.json'),source=sha(ROOT/'prose_sensor.py'),
                mini=sha(ENC/'hashes.txt'),features=sha(ROOT/'language.py'))
def collect():
    from language import torch,F,block,tokenizer,verify,load_file,DEPTH
    torch.set_num_threads(1)
    assert DEPTH==4
    put(ROOT/'prose-inputs.json',freeze())
    data=material()
    verify()
    token=tokenizer()
    weights=load_file(str(ENC/'model.safetensors'))
    sentences=[t[k]for t in data for k in ('text1','text2')]
    visible=np.array([measures(t)for t in sentences])
    pieces=[]
    for j,s in enumerate(sentences):
        ids=token.encode(s).ids
        assert len(ids)>2
        for start in range(1,len(ids)-1,192):
            pieces.append((j,[ids[0]]+ids[start:min(start+192,len(ids)-1)]+[ids[-1]]))
    order=sorted(range(len(pieces)),key=lambda i:len(pieces[i][1]))
    pooled=np.zeros((len(sentences),2,384))
    begin=time.perf_counter()
    for i in range(0,len(order),16):
        batch=[pieces[k]for k in order[i:i+16]]
        n=max(len(s)for _,s in batch)
        pos=torch.arange(n)[None,:]
        ids=torch.tensor([s+[0]*(n-len(s))for _,s in batch])
        sizes=torch.tensor([len(s)for _,s in batch])[:,None]
        mask=pos<sizes
        useful=((pos>0)&(pos<sizes-1))[:,:,None]
        x=weights['embeddings.word_embeddings.weight'][ids]+weights['embeddings.token_type_embeddings.weight'][0]
        x=x+weights['embeddings.position_embeddings.weight'][:n]
        x=F.layer_norm(x,(384,),weights['embeddings.LayerNorm.weight'],weights['embeddings.LayerNorm.bias'],1.e-12)
        for k in range(6):
            x=block(x,mask,weights,'encoder.layer.'+str(k)+'.')
            if k in (3,5):
                vectors=(x*useful).sum(1).numpy()
                np.add.at(pooled[:,int(k==5)],[idx for idx,_ in batch],vectors)
        if i%512==0:print('chunks',i,len(order),round(time.perf_counter()-begin,1),flush=True)
    pooled/=np.linalg.norm(pooled,axis=2,keepdims=True)
    assert np.isfinite(pooled).all() and np.isfinite(visible).all()
    path=T/'public.npz'
    if path.exists():
        with np.load(path)as z:
            assert np.allclose(z['visible'],visible)and np.allclose(z['pooled'],pooled,atol=.00001)
    else:np.savez(path,visible=visible,pooled=pooled)
    put(ROOT/'prose-sensors.json',dict(frozen=freeze(),digest=sha(path),pairs=len(data),windows=len(order),
            overlap_tasks=sum(bool(g)for g in duplicate_sets(data))))
if __name__=='__main__':
    assert __debug__
    for cmd in sys.argv[1:]:{'fetch':acquire,'features':collect}[cmd]()
