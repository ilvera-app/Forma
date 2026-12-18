"""Small unbatched numerical forward passes, including live tokenization and both independent sensors."""
import os
for variable in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[variable]='1'
os.environ['TOKENIZERS_PARALLELISM']='false'
from supply import ROOT,CACHE,load,put,sha,re,sys,hashbytes,json
from settlement import vote
from tokenizers import Tokenizer
from scipy.special import softmax,expit,ndtr
from pathlib import Path
import math,time,struct,psutil
import numpy as np
I=ROOT.parents[1]/'intent'
MINI=I/'relations/encoder'
NLI=CACHE/'entailment'
H='The identity of the person and the time of the event are important.'
SCOPE=('clarify','shared','personal','timed')
CODE=(0,15,3,1)
OPS=('edit','test','speed','design','translate','restart','print','backup','install','build','summarize','docs')
def words(s):return re.findall(r"[\w]+(?:-[\w]+)*|[^\w\s]",s.replace('’',"'").casefold())
def weights(file):
    # Trusted local hashes are checked by the caller. Map large lookup tables on demand.
    with file.open('rb') as f:
        n,=struct.unpack('<Q',f.read(8))
        if not (0<n<1_000_000):raise ValueError('bad header')
        head=json.loads(f.read(n))
    w={}
    for k,item in head.items():
        if k=='__metadata__':continue
        dtype={'F32':'<f4','F16':'<f2','I64':'<i8','I32':'<i4','BOOL':'?'}[item['dtype']]
        shape=tuple(item['shape'])
        a,b=item['data_offsets']
        if not 0<=a<b<=file.stat().st_size-n-8 or b-a!=math.prod(shape)*np.dtype(dtype).itemsize:raise ValueError('bad shape')
        w[k]=np.memmap(file,dtype=dtype,mode='r',offset=n+8+a,shape=shape) if b-a>32_000_000 else None
        if w[k] is None:
            with file.open('rb') as raw:
                raw.seek(n+8+a)
                w[k]=np.frombuffer(raw.read(b-a),dtype=dtype).reshape(shape)
    return w
def subset(w,key):
    return {k[len(key):]:v for k,v in w.items()if k.startswith(key)}
def gelu(x):return x*ndtr(x)
def unit(x):
    return x/np.linalg.norm(x,axis=-1,keepdims=True).clip(min=1.e-12)
def half(x):return x.astype(np.float16).astype(np.float32)
def fc(w,key,x):return x@w[key+'.weight'].T+w[key+'.bias']
def norm(w,key,x,eps=1.e-7):
    z=x-x.mean(-1,keepdims=True)
    return ((z/np.sqrt((z*z).mean(-1,keepdims=True)+eps))*w[key+'.weight'])+w[key+'.bias']
def conv(w,key,x):
    k=w[key+'.weight']
    r=k.shape[-1]//2
    shape=((0,0),)*(x.ndim-2)+((r,r),(0,0))
    windows=np.lib.stride_tricks.sliding_window_view(np.pad(x,shape),2*r+1,axis=-2)
    return windows.reshape(*x.shape[:-1],-1)@k.reshape(k.shape[0],-1).T+w[key+'.bias']
def table(t):
    enc=Tokenizer.from_file(str(t/'tokenizer.json'))
    enc.no_padding()
    enc.no_truncation()
    return enc
def heads(x,n=6):return x.reshape(-1,n,384//n).transpose(1,0,2)
def pooled(x,a,dim):
    return (softmax(a,axis=0)[:,:,None]*x.reshape(len(x),-1,dim)).sum(0).reshape(-1)
def relative(n):
    k=np.arange(n)
    delta=k[:,None]-k[None,:]
    if n>129:
        bucket=np.ceil(np.log(np.maximum(abs(delta),128)/128)/math.log(511/128)*127)+128
        delta=np.where(abs(delta)<=128,delta,(bucket*np.sign(delta)).astype(int))
    return delta[None]

class Universal:
    def __init__(self):
        for k,r in load(NLI/'sources.json').items():
            if sha(NLI/k)!=r['digest']:raise ValueError('changed sensor')
        self.reader=table(NLI)
        self.w=weights(NLI/'model.safetensors')
        rel=norm(self.w,'deberta.encoder.LayerNorm',self.w['deberta.encoder.rel_embeddings.weight'])
        self.parts=[]
        for i in range(12):
            w=subset(self.w,f'deberta.encoder.layer.{i}.')
            self.parts.append((w,heads(fc(w,'attention.self.query_proj',rel)),heads(fc(w,'attention.self.key_proj',rel))))
    def run(self,query,prompt=H,scope=False):
        if not query.strip():raise ValueError('empty request')
        e=self.reader.encode(query,prompt)
        n=len(e.ids)
        if n>256:raise ValueError('overlength')
        w=self.w
        x=norm(w,'deberta.embeddings.LayerNorm',w['deberta.embeddings.word_embeddings.weight'][e.ids])
        delta=relative(n)
        span=n-1
        plus=span+delta
        minus=span-delta
        band=slice(256-span,257+span)
        scale=np.float32(math.sqrt(192))
        for i,(layer,rq,rk)in enumerate(self.parts,1):
            q,k,v=[heads(fc(layer,'attention.self.'+name+'_proj',x)) for name in ('query','key','value')]
            scores=q@(k.transpose(0,2,1)/scale)
            c2p=np.take_along_axis(q@rk[:,band].transpose(0,2,1),plus,axis=2)
            p2c=np.take_along_axis(k@rq[:,band].transpose(0,2,1),minus,axis=2)
            attention=softmax(scores+(c2p/scale+p2c.transpose(0,2,1)/scale),axis=-1)
            h=(attention@v).transpose(1,0,2).reshape(n,384)
            y=norm(layer,'attention.output.LayerNorm',x+fc(layer,'attention.output.dense',h))
            x=norm(layer,'output.LayerNorm',y+fc(layer,'output.dense',gelu(fc(layer,'intermediate.dense',y))))
            if i==(6 if scope else 7):u=x
            if i==(10 if scope else 11):z=x
        if scope:
            index=[]
            for j,word in enumerate(query.split(' ')):index.extend([j]*(len(word)+1))
            ids=[index[b-1] if b>a and t==0 and query[a:b].strip()else -1 for (a,b),t in zip(e.offsets,e.type_ids)]
            raw=np.zeros((len(query.split(' '))+1,384),dtype=np.float32)
            np.add.at(raw,np.array(ids)+1,u+z+.5*x)
            return half(unit(raw[1:]))
        flags=np.array(e.type_ids)+1
        logits=fc(w,'classifier',gelu(fc(w,'pooler.dense',x[0])))
        return half(unit(.5*u+z+x)),flags,logits

def reading(w,v,flag,logits):
    h=gelu(fc(w,'stem.1',v*19.6))
    focus=fc(w,'focus',h+.2*w['side.weight'][flag])
    local=pooled(fc(w,'value.1',h),focus,12)
    z=np.concatenate((local,gelu(fc(w,'pool.0',h[0])),logits/4))
    return softmax(fc(w,'final.3',gelu(fc(w,'final.1',z))))
class Local:
    def __init__(self):
        for line in (MINI/'hashes.txt').read_text().splitlines():
            f,h,_=line.split()
            if sha(MINI/f)!=h:raise ValueError('changed base')
        self.reader=table(MINI)
        self.w=weights(MINI/'model.safetensors')
        self.layers=[subset(self.w,f'encoder.layer.{i}.')for i in range(6)]
    def encode(self,sequence,through=6):
        result=self.reader.encode(sequence,is_pretokenized=True)
        n=len(result.ids)
        if not sequence or n>256:raise ValueError('unsupported request')
        w=self.w
        x=w['embeddings.word_embeddings.weight'][result.ids]+w['embeddings.token_type_embeddings.weight'][0]
        x=norm(w,'embeddings.LayerNorm',x+w['embeddings.position_embeddings.weight'][:n],1.e-12)
        for i,layer in enumerate(self.layers[:through]):
            q,k,v=[heads(fc(layer,'attention.self.'+name,x),12) for name in ('query','key','value')]
            a=softmax(q@k.transpose(0,2,1)/np.float32(math.sqrt(32)),axis=2)
            y=(a@v).transpose(1,0,2).reshape(n,384)
            z=norm(layer,'attention.output.LayerNorm',x+fc(layer,'attention.output.dense',y),1.e-12)
            x=norm(layer,'output.LayerNorm',z+fc(layer,'output.dense',gelu(fc(layer,'intermediate.dense',z))),1.e-12)
            if i==3:left=x
        mapping=np.array([i if i is not None else -1 for i in result.word_ids])
        if through==4:return half(left),mapping
        fields=np.zeros((len(sequence)+1,384),dtype=np.float32)
        np.add.at(fields,mapping+1,.5*(x+left))
        return half(unit(fields[1:]))
def paired(w,x):
    z=gelu(fc(w,'stem.1',x*19.6))
    z+=gelu(conv(w,'mix',z))
    return softmax(fc(w,'decoder',pooled(fc(w,'features.1',z),fc(w,'focus',z),12)))
def objection(w,x):
    z=fc(w,'output',gelu(fc(w,'proj.1',x*17)))
    return (softmax(z[:,0])*z[:,1]).sum()
class Assistant:
    def __init__(self):
        self.semantic=Universal()
        self.local=Local()
        if sha(CACHE/'anchors.safetensors')!=load(ROOT/'anchor-lock.json')['heads']:raise ValueError('changed heads')
        params=weights(CACHE/'anchors.safetensors')
        self.scope=[subset(params,'paired.'+str(i)+'.')for i in range(2)]
        self.open=[subset(params,'open.'+str(i)+'.')for i in range(3)]
        self.effects=subset(params,'stable.0.')
        self.readers=[]
        for tag in ('plain','paired'):
            for f,h in load(ROOT/f'view-trained-{tag}.json')['weights'].items():
                if sha(CACHE/f)!=h:raise ValueError('changed claim model')
                self.readers.append(weights(CACHE/f))
        assert len(self.readers)==6
    def ask(self,text):
        evidence=self.semantic.run(text)
        second=np.mean([reading(w,*evidence)for w in self.readers],0)
        x=self.local.encode(words(text))
        first=np.mean([paired(w,x) for w in self.scope],0)
        doubt=expit(np.mean([objection(w,x) for w in self.open]))
        direct=int(vote(first[None],second[None])[0])
        decision=direct if doubt<.5 else 0
        return dict(scope=SCOPE[decision],code=CODE[decision],candidate=direct,actor_time=first.tolist(),
           consequence=second.tolist(),open=float(doubt),permission=None)

def verify(small=False):
    a=time.perf_counter()
    lang=Assistant()
    startup=time.perf_counter()-a
    priors=load(CACHE/'settlement-new_context.json')
    replies=load(CACHE/'open-intent.json')
    reference=replies['choices']['even_odds']
    inputs=load(CACHE/'public-ask.json')
    error=np.zeros(3);changed=[]
    clock=[]
    for j,s in enumerate(inputs):
        t=time.perf_counter()
        v=lang.ask(s)
        clock.append((time.perf_counter()-t)*1000)
        error=np.maximum(error,[np.max(np.abs(np.array(v['actor_time'])-priors['left'][j])),
            np.max(np.abs(np.array(v['consequence'])-priors['right'][j])),abs(v['open']-replies['scores'][j])])
        if SCOPE[reference[j]]!=v['scope']:changed.append(j)
        if j in (0,7) or j%192==191:print(j,round(clock[-1],1),len(changed),error,flush=True)
        if j==7 and small:return
    stats=dict(setup=startup,peak=psutil.Process().memory_info().peak_wset/2**20,time=np.percentile(clock,[50,95,99]).tolist(),
                 code=sha(Path(__file__)),decisions=len(inputs),changed=changed,error=error.tolist())
    print(stats,flush=True)
    assert not changed and error.max()<.002
    if not (ROOT/'fast.json').exists():put(ROOT/'fast.json',stats)
if __name__=='__main__':verify('tiny'in sys.argv)
