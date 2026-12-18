"""Train operation-specific evidence and participant-sensitive, nonlocal binding together."""
from scope_head import *
from reading import edge
from itertools import permutations
torch.set_num_threads(1)
STARTS=(1807,3037)
def pin():
    return {f:sha(ROOT/f)for f in ('roles.md','roles.py','reading.py','language.py','scope_head.py','scoping.py',
           'adapt.py','scopes-teaching.json','scopes-public.json','audit_language.py','panels.py','index-acts.json',
           '../../intent/linked/cross-effects-training.json')}
class Links(nn.Module):
    """Fixed-width participants, variable length turns. Each query can inspect the complete turn."""
    def __init__(self,width=48):
        super().__init__()
        self.norm=nn.LayerNorm(width)
        self.map=nn.Linear(width,3*width)
        self.geometry=nn.Embedding(33,3)
        self.mix=nn.Sequential(nn.Linear(width,width),nn.Dropout(.12))
        self.react=nn.Sequential(nn.LayerNorm(width),nn.Linear(width,80),nn.GELU(),nn.Dropout(.1),nn.Linear(80,width))
    def forward(self,h,valid):
        b,n,_=h.shape
        offset=torch.arange(n)[None]-torch.arange(n)[:,None]
        delta=self.geometry(offset.clamp(-16,16)+16).permute(2,0,1)
        q,k,v=self.map(self.norm(h)).reshape(b,n,3,3,16).permute(2,0,3,1,4).unbind(0)
        weights=(q@k.transpose(-1,-2))*.25+delta
        weights=weights.masked_fill(~valid[:,None,None],-torch.inf).softmax(-1)
        incoming=(weights@v).transpose(1,2).reshape(b,n,48)
        h=h+self.mix(incoming)
        return (h+self.react(h))*valid[:,:,None]
class Roles(nn.Module):
    def __init__(self):
        super().__init__()
        self.left=nn.Sequential(nn.Dropout(.17),nn.Linear(384,64),nn.GELU())
        self.right=nn.Sequential(nn.Dropout(.17),nn.Linear(384,64),nn.GELU())
        self.merge=nn.Sequential(nn.Dropout(.12),nn.Linear(128,64),nn.GELU())
        self.instance=nn.Linear(64,len(ACTIONS)+1)
        self.item=nn.Linear(9,24)
        self.stage=nn.Linear(64+24+len(ACTIONS)+1,48)
        self.near=nn.Conv1d(48,48,5,padding=2)
        self.relate=Links()
        self.share=nn.Conv1d(48,48,3,padding=1)
        self.sign=nn.Sequential(nn.LayerNorm(48),nn.Dropout(.1),nn.Linear(48,3))
        self.statement=nn.Linear(48,2*len(ACTIONS))
        self.desire=nn.Linear(64,len(ACTIONS))
    def forward(self,semantic,local,hint):
        n=hint.shape[2]
        x=self.left(semantic.float()*19.6)
        y=self.right(local.float()*19.6)
        batch=len(x)
        group=hint.shape[1]
        h=self.merge(torch.cat([x,y],2))
        a=self.instance(h)
        m=torch.cat([h,a.softmax(-1)],2)
        r=self.stage(torch.cat([m[:,None].expand(-1,group,-1,-1),self.item(hint)],3)).reshape(-1,n,48)
        valid=hint[:,:,:,2].flatten(0,1)>0
        r=r*valid[:,:,None]
        r=(r+F.gelu(self.near(r.transpose(1,2)).transpose(1,2)))*valid[:,:,None]
        r=self.relate(r,valid)
        r=r+F.gelu(self.share(r.transpose(1,2)).transpose(1,2))
        polarity=self.sign(r).reshape(batch,group,n,3)
        # A separate global assertion can place support away from the single annotated trigger.
        log=self.statement(r).reshape(batch,group,n,len(ACTIONS),2)
        v=self.desire(h)[:,None,:,:,None]
        evidence=(log+v).masked_fill(~valid.reshape(batch,group,n,1,1),-torch.inf)
        whole=torch.logsumexp(evidence,2)
        return a,polarity,whole
def get_batch(data,ix):
    ii,z,other,target=data
    op,sign,sets,feats,count=target
    n=int(feats[ix,0,:,2].sum(1).max())
    hint=feats[ix,:,:n]
    eligible=(torch.arange(3)[None,:]<count[ix,None])
    return (z[ii[ix],:n],other[ii[ix],:n],hint),eligible,op[ix,:n],sign[ix,:,:n],sets[ix]
def objective(net,data,ix):
    inputs,eligible,op,sign,gold=get_batch(data,ix)
    a,b,w=net(*inputs)
    p=signed_probs(a,b,eligible,inputs[-1][:,0,:,2]>0)
    old=target_loss((a,b,p,op,sign,gold))
    direct=F.binary_cross_entropy_with_logits(w[eligible],gold[eligible],reduction='sum')/len(ix)
    return old+.09*direct
def train():
    pins=pin()
    put(ROOT/'roles-lock.json',pins)
    rows=material('acts')[0]
    train=torch.where(train_split(rows))[0]
    data=arrays('teaching')
    size=torch.tensor([len(row[0]) for row in rows])
    for seed in STARTS:
        trial=CACHE/f'link-{seed}.safetensors'
        if trial.exists():continue
        begin=time.perf_counter()
        torch.manual_seed(seed)
        model=Roles()
        opt=torch.optim.AdamW(model.parameters(),lr=.0022)
        for e in range(10):
            if e==8:opt.param_groups[0]['lr']=.0006
            chunks=train[torch.argsort(size[train]+torch.rand(len(train))*10)].split(96)
            total=0.
            for j in torch.randperm(len(chunks)).tolist():
                opt.zero_grad(set_to_none=True)
                loss=objective(model,data,chunks[j])
                loss.backward()
                torch.nn.utils.clip_grad_norm_(model.parameters(),2)
                opt.step()
                total+=float(loss.detach())
            print('roles',seed,e+1,round(total/len(chunks),6),round(time.perf_counter()-begin,2),flush=True)
        assert pins==pin()
        temp=trial.with_suffix('.partial')
        save_file(model.state_dict(),str(temp))
        temp.rename(trial)
        put(ROOT/f'link-{seed}.json',dict(code=sha(ROOT/'roles-lock.json'),digest=sha(trial),
            training=batchkey(train.tolist()),corpus=batchkey(rows),parameters=sum(p.numel()for p in model.parameters())))
def models():
    bundle=[]
    for seed in STARTS:
        trial=CACHE/f'link-{seed}.safetensors'
        info=load(ROOT/f'link-{seed}.json')
        assert info['code']==sha(ROOT/'roles-lock.json')and sha(trial)==info['digest']
        m=Roles()
        m.load_state_dict(load_file(str(trial)))
        bundle.append(m.eval())
    return bundle
def decide(matrix,n):
    return sorted(edge(j,k+1,d+1) for j in range(n)for k in range(len(ACTIONS))for d in range(2)if matrix[j,k,d]>.5)
@torch.inference_mode()
def predict():
    assert pin()==load(ROOT/'roles-lock.json')
    bundle=models()
    rows=material('acts')[0]
    fitted=train_split(rows)
    existing={tuple(r[0])for r,t in zip(rows,fitted)if t}
    held=torch.where(~fitted)[0]
    teaching=arrays('teaching')
    def forecast(args,eligible):
        batch=[]
        for net in bundle:
            a,b,w=net(*args)
            p=signed_probs(a,b,eligible,args[-1][:,0,:,2]>0)
            batch.append((a.softmax(-1),b.softmax(-1),p,w.sigmoid()*eligible[:,:,None,None]))
        return [torch.stack(points).mean(0) for points in zip(*batch)]
    refs=[]
    for ix in held.split(64):
        args,eligible,_,_,gold=get_batch(teaching,ix)
        a,b,p,w=forecast(args,eligible)
        risks=(p-gold).abs().flatten(1).amax(1).tolist()
        refs.extend((rows[i][0],r)for i,r in zip(ix.tolist(),risks))
    threshold=quantile(refs)
    del teaching
    requests=public('acts')
    data=arrays('public')
    answers={k:[]for k in ('anchor','marginal','whole','mean')}
    drift=0.;covered=0
    for ix in torch.arange(len(requests)).split(48):
        args,eligible,*_=get_batch(data,ix)
        a,b,p,w=forecast(args,eligible)
        for idx in permutations((0,1,2)):
            if idx==(0,1,2):continue
            updated=forecast((*args[:2],args[-1][:,idx]),eligible[:,idx])
            values=[a,b[:,idx],p[:,idx],w[:,idx]]
            for base,permuted in zip(values,updated):
                drift=max(drift,float((base-permuted).abs().max()))
                assert torch.equal(base.argmax(-1),permuted.argmax(-1))and torch.equal(base>.5,permuted>.5)
            covered+=len(ix)
        for j,i in enumerate(ix.tolist()):
            seq,num,*_=requests[i]
            event=event_record(a[j],b[j],p[j],num,len(seq),threshold['threshold'])
            raw=event['direct']
            indicator=torch.zeros_like(p[j])
            for key in raw:
                op=ACTIONS.index(key[1:].lstrip('!'))
                indicator[int(key[0]),op,int('!' in key)]=1
            readings=dict(anchor=raw,marginal=decide(p[j],num),whole=decide(w[j],num),
                        mean=decide((indicator+p[j]+w[j])/3,num))
            event['disagree']=any(values!=raw for values in readings.values())
            answers['anchor'].append(event)
            for name in ('marginal','whole','mean'):
                answers[name].append(dict(direct=readings[name],permission=None,disagree=event['disagree']))
    assert drift<1.e-5 and covered==552*5
    info=dict(lock=sha(ROOT/'roles-lock.json'),overlap=[i for i,t in enumerate(requests)if tuple(t[0])in existing],
        quantile=threshold,permutations=covered,drift=drift,heads=[sha(ROOT/f'link-{s}.json')for s in STARTS])
    for k,out in answers.items():save('roles-'+k,'acts',out,info)
if __name__=='__main__':
    assert __debug__
    for cmd in sys.argv[1:]:{'fit':train,'forecast':predict}[cmd]()
