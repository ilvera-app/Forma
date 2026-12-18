"""Frozen story sensing. Never request rankings or feed in the human reference field."""
from prose_sensor import *
from collections import defaultdict
F=CACHE/'stories'
REVISION='282f27536a5d05ad4ce14298abcd70c45668fed2'
CSV='hanna_stories_annotations.csv'
def download():
    from releases import github
    repo='dig-team/hanna-benchmark-asg'
    F.mkdir(exist_ok=True)
    records=github(F,repo,REVISION,lambda k:k in (CSV,'README.md','LICENSE'))
    put(F/'sources.json',dict(repo=repo,revision=REVISION,files=records))
def stream():
    doc=load(F/'sources.json')
    assert doc['revision']==REVISION and doc['files'][CSV]['digest']==sha(F/CSV)
    with (F/CSV).open(encoding='utf-8-sig',newline='')as f:yield from csv.DictReader(f)
def public_corpus():
    v=defaultdict(set)
    for row in stream():
        v[row['Prompt']].add(row['Story'])
    assert len(v)==96 and all(len(values)==11 for values in v.values())
    prompts=sorted(v,key=lambda p:hashbytes(('unseen-creative-1.'+p).encode()))
    items=[s for p in prompts for s in sorted(v[p],key=lambda t:hashbytes(t.encode()))]
    assert len(set(items))==1056
    return prompts,items
def variety(sentence):
    ws=re.findall(r'\w+',sentence.casefold())
    if not ws:return np.zeros(27)
    n=len(ws)
    frac=[]
    for k in (2,3,4,6,9):
        pieces=[tuple(ws[i:i+k])for i in range(n-k+1)]
        frac.append(len(set(pieces))/max(1,len(pieces)))
    freq=np.array(list(Counter(ws).values()))/n
    return np.r_[measures(sentence),frac,-(freq*np.log(freq)).sum(),len(set(sentence))/max(1,len(sentence))]
def source():
    return dict(plan=sha(ROOT/'creativity.md'),inputs=sha(F/'sources.json'),source=sha(ROOT/'story_text.py'),
        features=sha(ROOT/'prose_sensor.py'),sensors=sha(ENC/'hashes.txt'),implementation=sha(ROOT/'language.py'))
def build():
    from language import torch,F as func,block,tokenizer,verify,load_file
    put(ROOT/'story-sensor-lock.json',source())
    torch.set_num_threads(1)
    prompts,items=public_corpus()
    verify()
    token=tokenizer()
    weights=load_file(str(ENC/'model.safetensors'))
    sentences=prompts+items
    features=np.array([variety(s)for s in sentences])
    ids=[];ranges=[]
    for s in sentences:
        sub=token.encode(s).ids
        assert len(sub)>2
        start=len(ids)
        for a in range(1,len(sub)-1,192):
            ids.append([sub[0],*sub[a:min(len(sub)-1,a+192)],sub[-1]])
        ranges.append((start,len(ids)))
    pooled=np.zeros((len(ids),2,384))
    order=sorted(range(len(ids)),key=lambda i:len(ids[i]))
    begin=time.perf_counter()
    for i in range(0,len(order),16):
        ix=order[i:i+16]
        batch=[ids[j]for j in ix]
        n=max(map(len,batch))
        pos=torch.arange(n)[None]
        v=torch.tensor([p+[0]*(n-len(p))for p in batch])
        sz=torch.tensor([len(p)for p in batch])[:,None]
        useful=((pos>0)&(pos<sz-1))[:,:,None]
        x=weights['embeddings.word_embeddings.weight'][v]+weights['embeddings.token_type_embeddings.weight'][0]
        x=x+weights['embeddings.position_embeddings.weight'][:n]
        x=func.layer_norm(x,(384,),weights['embeddings.LayerNorm.weight'],weights['embeddings.LayerNorm.bias'],1.e-12)
        for k in range(6):
            x=block(x,pos<sz,weights,'encoder.layer.'+str(k)+'.')
            if k in (3,5):pooled[ix,int(k==5)]=(x*useful).sum(1).numpy()
        if i%512==0:print('story chunks',i,'/',len(ids),round(time.perf_counter()-begin,1),flush=True)
    def unit(x):return x/np.linalg.norm(x,axis=-1,keepdims=True).clip(min=1.e-10)
    cues=[];views=[]
    for a,b in ranges:
        z=unit(pooled[a:b])
        movement=(z[1:]*z[:-1]).sum(2) if b-a>1 else np.ones((1,2))
        cues.append(np.r_[movement.min(0),movement.mean(0),movement.std(0),b-a])
        views.append(np.stack((unit(pooled[a:b].sum(0)),z[0],z[-1])))
    summary=np.hstack([features,cues])
    tables=dict(views=np.array(views),surface=summary)
    assert all(np.isfinite(v).all()for v in tables.values())
    path=F/'observations.npz'
    if path.exists():
        with np.load(path)as z:
            for k,v in tables.items():assert np.allclose(v,z[k],atol=1.e-6)
    else:np.savez(path,**tables)
    put(ROOT/'story-sensor.json',dict(inputs=source(),file=sha(path),views=len(views),windows=len(ids),
        shapes={k:list(v.shape)for k,v in tables.items()}))
if __name__=='__main__':
    assert __debug__
    for cmd in sys.argv[1:]:{'fetch':download,'sense':build}[cmd]()
