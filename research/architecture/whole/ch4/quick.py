"""Single-example DeBERTa-v2 inference for the pinned published NLI weights, no generation."""
from counter_learning import H,View,NLI,ROOT,CACHE,SEEDS,Tokenizer,torch,nn,F,load,load_file,put,sha
import time,math,psutil,sys
torch.set_num_threads(1)
def dense(w,x,k):
    return F.linear(x,w[k+'.weight'],w[k+'.bias'])
def norm(w,x,k):
    return F.layer_norm(x,(384,),w[k+'.weight'],w[k+'.bias'],1.e-7)
def multi(v):
    return v.reshape(-1,6,64).transpose(0,1)
def project(w,k,x):
    return multi(dense(w,x,k+'attention.self.query_proj')),multi(dense(w,x,k+'attention.self.key_proj'))
def prefixes():
    return ['deberta.encoder.layer.'+str(i)+'.' for i in range(12)]
def relative(length):
    positions=torch.arange(length)
    delta=positions[:,None]-positions[None,:]
    if length>129:
        bucket=(torch.log(delta.abs().clamp(min=128)/128)/math.log(511/128)*127).ceil()+128
        delta=torch.where(delta.abs()<=128,delta,bucket.long()*delta.sign())
    return delta.expand(6,length,length)
class Rapid:
    @torch.inference_mode()
    def __init__(self):
        info=load(NLI/'sources.json')
        for k,r in info.items():assert sha(NLI/k)==r['digest']
        self.tokenizer=Tokenizer.from_file(str(NLI/'tokenizer.json'))
        self.tokenizer.no_padding()
        self.tokenizer.no_truncation()
        w=self.weights=load_file(str(NLI/'model.safetensors'))
        rel=norm(w,w['deberta.encoder.rel_embeddings.weight'],'deberta.encoder.LayerNorm')
        self.positions={p:project(w,p,rel)for p in prefixes()}
        self.scale=math.sqrt(3*64)
        self.readers={}
    def add(self,mode):
        state=load(ROOT/f'view-trained-{mode}.json')
        assert state['sensor']==sha(NLI/'model.safetensors')
        models=[]
        for seed in SEEDS:
            file=CACHE/f'view-{mode}-{seed}.safetensors'
            assert state['weights'][file.name]==sha(file)
            net=View()
            net.load_state_dict(load_file(str(file)))
            models.append(net.eval())
        self.readers[mode]=models
        return self
    @torch.inference_mode()
    def encode(self,text):
        if not isinstance(text,str) or not text.strip():raise ValueError('missing request')
        e=self.tokenizer.encode(text,H)
        size=len(e.ids)
        if size>256:raise ValueError('unsupported length')
        w=self.weights
        x=norm(w,w['deberta.embeddings.word_embeddings.weight'][torch.tensor(e.ids)],'deberta.embeddings.LayerNorm')
        # Precompute the projections once. At decision time only the visible distance band matters.
        delta=relative(size)
        span=min(size-1,255)
        plus=delta+span
        minus=-delta+span
        band=slice(256-span,256+span+1)
        for k,p in enumerate(prefixes(),1):
            q,key=project(w,p,x)
            value=multi(dense(w,x,p+'attention.self.value_proj'))
            rq,rk=self.positions[p]
            content=torch.bmm(q,key.transpose(1,2)/self.scale)
            fwd=torch.gather(torch.bmm(q,rk[:,band].transpose(1,2)),2,plus)
            rev=torch.gather(torch.bmm(key,rq[:,band].transpose(1,2)),2,minus)
            a=content+(fwd/self.scale+rev.transpose(1,2)/self.scale)
            v=torch.bmm(a.softmax(-1),value).transpose(0,1).reshape(size,384)
            h=norm(w,x+dense(w,v,p+'attention.output.dense'),p+'attention.output.LayerNorm')
            x=norm(w,h+dense(w,F.gelu(dense(w,h,p+'intermediate.dense')),p+'output.dense'),p+'output.LayerNorm')
            if k==7:left=x
            if k==11:right=x
        score=dense(w,F.gelu(dense(w,x[:1],'pooler.dense')),'classifier')
        return F.normalize(.5*left+right+x,dim=-1).half()[None],(torch.tensor(e.type_ids)+1)[None],score
    @torch.inference_mode()
    def forecast(self,text):
        encoded=self.encode(text)
        return {k:torch.stack([net(*encoded).softmax(1)for net in models]).mean(0)[0]for k,models in self.readers.items()}

def profile(modes,small):
    start=time.perf_counter()
    net=Rapid()
    for mode in modes:net.add(mode)
    setup=time.perf_counter()-start
    cases=load(CACHE/'public-ask.json')
    reference={k:load(CACHE/('predictions-claim-'+k+'.json'))for k in modes}
    failures=0;worst=0.;timing=[]
    peak=lambda:psutil.Process().memory_info().peak_wset/2**20
    print('startup',round(setup,1),'memory',round(peak(),1),flush=True)
    for i,text in enumerate(cases):
        now=time.perf_counter()
        vals=net.forecast(text)
        timing.append((time.perf_counter()-now)*1000)
        for name,value in vals.items():
            ref=reference[name][i]
            p=value.tolist()
            err=max(abs(a-b)for a,b in zip(p,ref['distribution']))
            worst=max(err,worst)
            failures+=int((int(value.argmax()) if value.max()>=.8 else 0)!=ref['direct'])
        if (i+1)%128==0 or i in (0,7):
            print(i,round(timing[-1],1),round(peak(),1),round(worst,6),failures,flush=True)
        if small and i==7:return
    stats=dict(count=len(timing),inputs=sha(CACHE/'public-ask.json'),sensor=sha(NLI/'model.safetensors'),code=sha(ROOT/'quick.py'),
                models=modes,p50=sorted(timing)[len(timing)//2],p95=sorted(timing)[math.ceil(.95*len(timing))-1],startup=setup,
                peak_mib=peak(),changed=failures,drift=worst)
    print(stats,flush=True)
    path=ROOT/('compact-'+'-'.join(modes)+'.json')
    if not path.exists():put(path,stats)
    assert failures==0 and worst<.002
if __name__=='__main__':
    assert __debug__
    profile([s for s in sys.argv[1:] if s!='tiny'],'tiny'in sys.argv)
