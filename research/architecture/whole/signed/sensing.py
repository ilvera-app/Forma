"""Numerical role observations. No SQL statements, grades or database contents."""
from storehouse import *
import os,time,math,itertools
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
os.environ['TOKENIZERS_PARALLELISM']='false'
import numpy as np
from functools import lru_cache
from collections import defaultdict
I=D.parents[1]/'intent'

@lru_cache(maxsize=100000)
def tokenize(s):
    v=unicodedata.normalize('NFKC',s).casefold().replace('_',' ')
    return tuple(re.findall(r'\w+|[^\w\s]',v))or ('_',)
@lru_cache(maxsize=50000)
def sub(w):
    key='#'+w+'$'
    return set(key[i:i+2] for i in range(len(key)-1))
def hash_token(w,n):
    if w.isdecimal():w='##'
    return 1+int(hashbytes(w.encode('utf-8'))[:8],16)%n
def provenance():
    return dict(catalog=sha(RAW/'catalog.json'),base=sha(D/'population.json'),method=sha(D/'sensing.py'),
            text={k:sha(I/k)for k in ('closure/compact.py','closure/kernel.py','assurance/features.py',
                                        'relations/encoder/hashes.txt','relations/encoder/model.safetensors')})

def schema_view(t):
    terms=[]
    for h in t['tables']:
        name=list(dict.fromkeys(tokenize(h['name'])+tokenize(h['literal'])))
        fields=[list(dict.fromkeys(tokenize(x)+tokenize(y)))for x,y,k in h['fields']]
        if not fields:fields=[['_']]
        terms.append(dict(name=name,fields=fields,types=[k for x,y,k in h['fields']]))
    return terms
def graph(t):
    n=len(t['tables'])
    g=np.zeros((n,n),dtype='f')
    for u,v in t['relations']:g[u,v]=g[v,u]=1.
    return g

@lru_cache(maxsize=200000)
def affinity(a,b):
    if not a.isalnum() or not b.isalnum():return 0.
    if a==b:return 1.
    return len(sub(a)&sub(b))/len(sub(a)|sub(b))

def link_features(question,schema,g,encoded,hidden):
    qwords=set(question)
    n=len(schema);length=len(question)
    edges=np.zeros((n,length,10),dtype='f')
    fields=[]
    for j,item in enumerate(schema):
        title=item['name']
        cells=set(sum(item['fields'],[]))
        features=[]
        for section in (title,cells):
            overlaps=qwords&set(section)
            features.extend([math.log1p(len(section)),len(overlaps),len(overlaps)/max(len(section),1)])
        kinds=Counter(item['types'])
        features.extend([kinds[x]/max(1,len(item['types']))for x in ('text','number','time','boolean','others')])
        features.extend([math.log1p(len(item['fields'])),math.log1p(float(g[j].sum())),math.log1p(n)])
        fields.append(features)
        for k,w in enumerate(question):
            edges[j,k,:4]=[float(w in title),float(w in cells),max(affinity(w,v)for v in title),
                           max(affinity(w,v)for v in cells)]
        a,z=hidden[j]
        edges[j,:,4]=(encoded@a.T).max(1)
        edges[j,:,5]=(encoded@z.T).max(1)
    edges[:,:,6:]=edges[:,:,:4]-edges[:,:,:4].mean(0,keepdims=True)
    return np.array(fields,dtype='f'),edges
def path(k):return RAW/('features-'+k)
def ensure(k):
    root=path(k)
    x=load(root/'manifest.json')
    assert provenance()==x['method']
    for name,value in x['arrays'].items():assert sha(root/name)==value
    return x

def make(part):
    _,all_schema=inputs(part)
    root=path(part)
    root.mkdir(exist_ok=True)
    if (root/'manifest.json').exists():
        ensure(part);return
    rows,_=inputs(part)
    now=time.perf_counter()
    sys.path.insert(0,str(I/'assurance'))
    import features,torch
    torch.set_num_threads(1)
    local={z:all_schema[z] for z in sorted(set(r['catalog']for r in rows))}
    schemas={k:schema_view(v)for k,v in local.items()}
    wordings=[tokenize(q['request'])for q in rows]
    labels=[tuple(w) for schema in schemas.values()for x in schema for w in [x['name'],*x['fields']]]
    sentences=list(dict.fromkeys(wordings+labels))
    encode=features.Encoder()
    vectors={}
    for i in range(0,len(sentences),1024):
        seqs=sentences[i:i+1024]
        values=features.minibatch(encode,[list(v)for v in seqs])
        for tokenized,mat in zip(seqs,values,strict=True):
            vectors[tokenized]=mat[:,1].float().numpy().copy()
        print(part,i,len(sentences),round(time.perf_counter()-now,1),flush=True)
    def header(z):
        vec=vectors[tuple(z['name'])]
        fields=np.stack([vectors[tuple(v)].mean(0) for v in z['fields']])
        return vec,fields/np.linalg.norm(fields,axis=1,keepdims=True).clip(min=1.e-9)
    hidden={k:[header(row) for row in group] for k,group in schemas.items()}
    graph_by={k:graph(v)for k,v in local.items()}
    numerical=defaultdict(list)
    for j,(row,question) in enumerate(zip(rows,wordings)):
        key=row['catalog'];entities=schemas[key];net=graph_by[key]
        q=vectors[question];n=len(question)
        field,edges=link_features(question,entities,net,q,hidden[key])
        x=[[float(w.isdecimal()),float(w.isalpha()),math.log1p(len(w)),j/n,(n-1-j)/n,float(j==0),float(j==n-1),
            edges[:,j,0].mean(),edges[:,j,1].mean(),edges[:,j,2].max(),edges[:,j,3].max()]for j,w in enumerate(question)]
        tok=[[hash_token(w,16384),hash_token(w[:3],2048),hash_token(w[-3:],2048)] for w in question]
        title=[hash_token(w,16384)for z in entities for w in z['name']]
        names=[np.concatenate((a.mean(0),b.mean(0)))for a,b in hidden[key]]
        metadata=dict(size=[n,len(entities)],features=x,tokens=tok,q=q.astype('e'),tables=field,headers=names,
                      links=edges.reshape(-1,edges.shape[-1]),graph=net.ravel(),lengths=[len(z['name'])for z in entities],tid=title)
        for slot,v in metadata.items():numerical[slot].append(v)
    saved={}
    for k,data in numerical.items():
        a=np.array(data) if k=='size'else np.concatenate([np.asarray(v) for v in data])
        wt='i' if k in ('size','tokens','lengths','tid')else 'e'if k in ('q','headers')else 'f'
        a=np.asarray(a,dtype=wt)
        assert np.isfinite(a).all()
        file=root/(k+'.npy')
        if file.exists():assert np.array_equal(a,np.load(file,allow_pickle=False))
        else:np.save(file,a,allow_pickle=False)
        saved[file.name]=sha(file)
    put(root/'manifest.json',dict(arrays=saved,method=provenance()))
    print('done',part,len(rows),round(time.perf_counter()-now,1),flush=True)
if __name__=='__main__':
    assert __debug__
    for part in sys.argv[1:]:
        assert part in ('fit','dev','test')
        make(part)
