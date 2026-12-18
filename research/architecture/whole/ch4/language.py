"""Train an adapted boundary on the two old training corpora. No access to evaluation."""
from supply import ROOT,CACHE,load,put,sha,hashbytes,Path,sys,json
import math,torch,random,time
from torch import nn
import torch.nn.functional as F
import numpy as np
from tokenizers import Tokenizer
from safetensors.torch import load_file,save_file
I=ROOT.parents[1]/'intent'
sys.path.insert(0,str(I/'closure'))
from kernel import words,unmark
sys.path.insert(0,str(I/'assurance'))
from constraints import ACTIONS
torch.set_num_threads(1)
DEPTH=4
SENSOR=I/'relations/encoder'
SCOPE=('clarify','shared','personal','timed')
CODE=(0,15,3,1)
PAIRS=I/'conditional/pairs.json'
ACTS=I/'linked/cross-effects-training.json'
def verify():
    for line in (SENSOR/'hashes.txt').read_text().splitlines():
        filename,digest,_=line.split()
        assert sha(SENSOR/filename)==digest
def tokenizer():
    t=Tokenizer.from_file(str(SENSOR/'tokenizer.json'))
    t.no_padding()
    t.no_truncation()
    return t

def signed_words(names,focus,tokens):
    names=[n.casefold() for n in names]
    assert 0<len(names)<=3 and 0<=focus<len(names) and len(set(names))==len(names)
    assert all(words(n)==[n] for n in names)
    mentions=[names.index(w) if w in names else -1 for w in tokens]
    seen={}
    out=[seen.setdefault(idx,('alpha','beta','gamma')[len(seen)] if idx not in seen else seen[idx]) if idx>=0 else w for idx,w in zip(mentions,tokens)]
    return out,mentions

def block(x,mask,w,prefix):
    n,t,d=x.shape
    def dense(x,s):return F.linear(x,w[prefix+s+'.weight'],w[prefix+s+'.bias'])
    def norm(x,s):return F.layer_norm(x,(d,),w[prefix+s+'.weight'],w[prefix+s+'.bias'],1e-12)
    q,k,v=[dense(x,'attention.self.'+nme).reshape(n,t,12,32).transpose(1,2) for nme in ('query','key','value')]
    y=F.scaled_dot_product_attention(q,k,v,attn_mask=mask[:,None,None,:])
    x=norm(x+dense(y.transpose(1,2).reshape(n,t,d),'attention.output.dense'),'attention.output.LayerNorm')
    return norm(x+dense(F.gelu(dense(x,'intermediate.dense')),'output.dense'),'output.LayerNorm')

def encode(seqs,tokenizer,w):
    parsed=[tokenizer.encode(seq,is_pretokenized=True) for seq in seqs]
    n=max(len(p.ids) for p in parsed)
    if n>256 or any(not s for s in seqs):raise ValueError('unsupported length')
    ids=torch.tensor([p.ids+[0]*(n-len(p.ids)) for p in parsed])
    mask=torch.arange(n)[None,:]<torch.tensor([len(p.ids) for p in parsed])[:,None]
    x=w['embeddings.word_embeddings.weight'][ids]+w['embeddings.token_type_embeddings.weight'][0]
    x=F.layer_norm(x+w['embeddings.position_embeddings.weight'][:n],(384,),w['embeddings.LayerNorm.weight'],w['embeddings.LayerNorm.bias'],1e-12)
    for i in range(DEPTH):x=block(x,mask,w,'encoder.layer.'+str(i)+'.')
    links=torch.full((len(seqs),n),-1,dtype=torch.int64)
    for i,p in enumerate(parsed):
        links[i,:len(p.ids)]=torch.tensor([ind if ind is not None else -1 for ind in p.word_ids])
        assert len(set(links[i].tolist()))==1+len(seqs[i])
    return x.half(),mask,links

def archive():
    tasks=[]
    for names,f,text,tags in load(ACTS):
        tokens,pos=unmark(text)
        z,m=signed_words(names,f,tokens)
        assert len(pos)==len(tags)
        truth=[[i,ACTIONS.index(op)+1,[int(binds.get(str(j),0)) for j in range(len(names))]] for i,(op,binds) in zip(pos,tags,strict=True)]
        tasks.append((z,len(names),f,m,truth))
    questions=[]
    for label,a,b,start in load(PAIRS):
        s,t=words(a),words(b)
        assert t[start:start+len(s)]==s
        questions.append((s,t,start,SCOPE.index(label)))
    return tasks,questions

def batchkey(seqs):
    return hashbytes(json.dumps(seqs,ensure_ascii=True,separators=(',',':')).encode())

def cache(tag,tokens):
    unique=list(dict.fromkeys(map(tuple,tokens)))
    key=batchkey(unique)
    place=CACHE/('states-'+tag+'-'+key[:12]+'-'+str(DEPTH)+'.safetensors')
    if not place.exists():
        start=time.time()
        verify()
        t=tokenizer()
        w=load_file(str(SENSOR/'model.safetensors'))
        batches=[]
        order=sorted(range(len(unique)),key=lambda i:len(unique[i]))
        for i in range(0,len(order),64):
            batch=order[i:i+64]
            batches.append(encode([unique[i] for i in batch],t,w))
            if i%2048==0:print(tag,i,'/',len(order),'time',round(time.time()-start,1),flush=True)
        width=max(b[0].shape[1] for b in batches)
        table={}
        for idx,(name,value) in enumerate([('x',0.),('valid',0),('word',-1)]):
            base=batches[0][idx]
            full=torch.full((len(order),width,*base.shape[2:]),value,dtype=base.dtype)
            for i,b in enumerate(batches):
                v=b[idx]
                full[order[i*64:(i+1)*64],:v.shape[1]]=v
            table[name]=full
        temp=place.with_suffix('.partial')
        save_file(table,str(temp),metadata={'hash':key,'depth':str(DEPTH),'base':sha(SENSOR/'model.safetensors')})
        temp.rename(place)
        print(tag,'done',place.stat().st_size,flush=True)
    index={k:i for i,k in enumerate(unique)}
    return torch.tensor([index[tuple(k)] for k in tokens]),load_file(str(place))

def material(kind):
    actions,questions=archive()
    if kind=='acts':return actions,[x[0] for x in actions]
    if kind=='ask':return questions,[r[j] for j in range(2) for r in questions]
    raise ValueError(kind)

if __name__=='__main__':
    assert __debug__
    for tag in sys.argv[1:]:
        data,seq=material(tag)
        print(tag,len(data),len(seq),flush=True)
        ids,table=cache(tag,seq)
        print(table['x'].shape,flush=True)
