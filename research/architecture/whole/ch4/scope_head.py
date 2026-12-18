"""Frozen semantic channels and a trained, directed edge between each cue and its scope."""
from scoping import *
from reading import tables,train_split,spans,input_batch,cache,signed_probs,quantile,event_record,save,ACTIONS
import math
SEEDS=(119,457)
def numerical(tag):
    rows=sets(tag)
    unique=list(dict.fromkeys(map(tuple,rows)))
    meta=load(ROOT/f'scopes-{tag}.json')
    assert batchkey([unique,RELATION,sha(ROOT/'scoping.py'),sha(NLI/'model.safetensors')])==meta['code']and meta['source']==batchkey(rows)
    folder=CACHE/('scoping-'+tag)
    locations={key:i for i,key in enumerate(unique)}
    width=max(map(len,unique))
    buf=torch.zeros(len(unique),width,384,dtype=torch.float16)
    seen=set()
    for name,h in meta['files'].items():
        loc=folder/name
        assert sha(loc)==h
        rec=load_file(str(loc))
        ix,z=rec['index'],rec['x']
        assert len(set(ix.tolist())&seen)==0
        seen.update(ix.tolist())
        buf[ix,:z.shape[1]]=z
    assert len(seen)==len(unique)
    return torch.tensor([locations[tuple(s)]for s in rows]),buf
def old_vectors(tag):
    rows=sets(tag)
    idx,table=cache('acts'if tag=='teaching'else 'trial-acts',rows)
    n=int(table['word'].max())+1
    old=torch.zeros(len(table['word']),n,384,dtype=torch.float16)
    for ix in torch.arange(len(old)).split(128):
        m,valid,word=input_batch(ix,table)
        val=torch.bmm(spans(word,n),m.float())
        old[ix]=F.normalize(val,dim=-1).half()
    return idx,old
def get_aux():
    idx,signals=numerical('auxiliary')
    entries=scopes()
    width=signals.shape[1]
    direction=torch.zeros((len(entries),width,width),dtype=torch.bool)
    cue=torch.zeros((len(entries),width),dtype=torch.bool)
    for i,(text,pairs)in enumerate(entries):
        for take,related in pairs:
            cue[i,take]=1
            for k in take:direction[i,k,related]=1
    return idx,signals,torch.tensor([len(row[0])for row in entries]),cue,direction

class Interpreter(nn.Module):
    def __init__(self,mode):
        super().__init__()
        self.mode=mode
        self.linguistic=nn.Sequential(nn.Dropout(.18),nn.Linear(384,64),nn.GELU())
        self.lexical=nn.Sequential(nn.Dropout(.20),nn.Linear(384,64),nn.GELU())
        self.turn=nn.Sequential(nn.Dropout(.18),nn.Linear(128,80),nn.GELU())
        self.arrow=nn.Linear(64,49)
        self.position=nn.Embedding(25,1)
        self.occurrence=nn.Sequential(nn.Dropout(.12),nn.Linear(84,len(ACTIONS)+1))
        self.reference=nn.Linear(9,24)
        self.merge=nn.Linear(108,64)
        self.bind=nn.ModuleList(nn.Conv1d(64,64,5,padding=2)for _ in range(3))
        self.polarity=nn.Linear(64,3)
    def scope(self,x):
        states=self.linguistic(x.float()*19.6)
        cue,a,b=self.arrow(states).split((1,24,24),-1)
        r=torch.arange(x.shape[1])
        offsets=(r[None]-r[:,None]).clamp(-12,12)+12
        z=torch.bmm(a,b.transpose(1,2))/math.sqrt(24)+self.position(offsets).squeeze(-1)
        return states,cue.squeeze(2),z
    def forward(self,language,local,hint):
        x,cue,scope=self.scope(language)
        y=self.lexical(local.float()*19.6)
        if self.mode=='local':x=x*0
        if self.mode=='semantic':y=y*0
        r=self.turn(torch.cat((x,y),-1))
        mask=hint[:,0,:,2]
        q=cue.sigmoid()*mask
        support=(scope.sigmoid()*q[:,:,None]).transpose(1,2)
        u=support.amax(2)
        v=1-(1-support).prod(2)
        extra=torch.stack((q,u,v,q*v),-1)
        if self.mode=='local':extra=extra*0
        base=torch.cat([r,extra],-1)
        operation=self.occurrence(base)
        body=self.merge(torch.cat([base[:,None].expand(-1,3,-1,-1),self.reference(hint)],3)).flatten(0,1)
        live=mask[:,None,:,None].expand(-1,3,-1,-1).flatten(0,1)
        h=body*live
        for conv in self.bind:h=(h+F.gelu(conv(h.transpose(1,2)).transpose(1,2)))*live
        return operation,self.polarity(h).unflatten(0,(-1,3))

def text_loss(model,ix,aux):
    index,vec,sizes,cue,direction=aux
    n=int(sizes[ix].max())
    z,h,edges=model.scope(vec[index[ix],:n])
    exists=torch.arange(n)[None,:]<sizes[ix,None]
    marks=cue[ix,:n]
    bits=F.binary_cross_entropy_with_logits(h,marks.float(),pos_weight=torch.tensor(10.),reduction='none')
    a=bits[exists].mean()
    within=marks[:,:,None]&exists[:,None,:]
    b=F.binary_cross_entropy_with_logits(edges[within],direction[ix,:n,:n][within].float()) if within.any() else 0
    return a+.55*b
def arrays(tag):
    idx,z=numerical(tag)
    js,vec=old_vectors(tag)
    assert torch.equal(js,idx)and z.shape==vec.shape
    rows=material('acts')[0]if tag=='teaching'else public('acts')
    return idx,z,vec,tables('acts',rows)
def call(net,all_data,ix):
    ii,z,other,target=all_data
    op,sign,sets,feats,count=target
    n=int(feats[ix,0,:,2].sum(1).max())
    a,b=net(z[ii[ix],:n],other[ii[ix],:n],feats[ix,:,:n])
    y=op[ix,:n]
    tags=sign[ix,:,:n]
    eligible=(torch.arange(3)[None,:]<count[ix,None])
    edges=signed_probs(a,b,eligible,feats[ix,0,:n,2]>0)
    return a,b,edges,y,tags,sets[ix]
def target_loss(result):
    a,b,p,y,t,goal=result
    op=F.cross_entropy(a.transpose(1,2),y,weight=torch.tensor([1.]+[3.]*len(ACTIONS)))
    role=F.cross_entropy(b.permute(0,3,1,2),t,reduction='none')
    weight=(.13+y.gt(0)[:,None])
    result=F.binary_cross_entropy(p.clamp(.000001,.999999),goal,reduction='sum')/len(y)
    return op+.65*(role*weight).sum()/(weight*t.ne(-100)).sum()+.12*result
def fit(mode):
    begin=time.time()
    data=arrays('teaching')
    rows=material('acts')[0]
    split=train_split(rows)
    train=torch.where(split)[0]
    size=torch.tensor([len(r[0]) for r in rows])
    aux=get_aux() if mode=='scope' else None
    for seed in SEEDS:
        path=CACHE/f'signed-{mode}-{seed}.safetensors'
        if path.exists():continue
        torch.manual_seed(seed)
        model=Interpreter(mode)
        opt=torch.optim.AdamW(model.parameters(),lr=.002)
        for e in range(10):
            if e==8:opt.param_groups[0]['lr']=.0006
            # Bucket by noisy length to reduce padding without using the assignment.
            ids=train[torch.argsort(size[train]+torch.rand(len(train))*10)]
            rounds=ids.split(96)
            if aux is not None:
                order=torch.argsort(aux[2]+torch.rand(len(aux[0]))*12)
                extra=order.split(32)
            for i in torch.randperm(len(rounds)).tolist():
                ix=rounds[i]
                loss=target_loss(call(model,data,ix))
                if aux is not None:loss=loss+.25*text_loss(model,extra[i%len(extra)],aux)
                opt.zero_grad(set_to_none=True)
                loss.backward()
                torch.nn.utils.clip_grad_norm_(model.parameters(),2)
                opt.step()
            if e in (0,4,9):print(mode,seed,e,float(loss.detach()),round(time.time()-begin,1),flush=True)
        save_file(model.state_dict(),str(path.with_suffix('.partial')))
        path.with_suffix('.partial').rename(path)
        put(ROOT/f'signed-{mode}-{seed}.json',dict(code=sha(ROOT/'scope_head.py'),weights=sha(path),corpus=batchkey(rows),training=batchkey(train.tolist()),
            auxiliary=sha(ROOT/'scopes-auxiliary.json') if aux is not None else None,observations=sha(ROOT/'scopes-teaching.json')))
def restore(mode,seeds):
    models=[]
    for seed in seeds:
        p=CACHE/f'signed-{mode}-{seed}.safetensors'
        m=load(ROOT/f'signed-{mode}-{seed}.json')
        assert m['code']==sha(ROOT/'scope_head.py')and sha(p)==m['weights']
        net=Interpreter(mode)
        net.load_state_dict(load_file(str(p)))
        models.append(net.eval())
    return models

@torch.inference_mode()
def infer(mode,seeds=SEEDS):
    rows=material('acts')[0]
    fit=train_split(rows)
    hold=torch.where(~fit)[0]
    models=restore(mode,seeds)
    def forecast(data,ix):
        result=[call(net,data,ix) for net in models]
        return [torch.stack([z[k].softmax(-1) if k<2 else z[k]for z in result]).mean(0)for k in range(3)]
    data=arrays('teaching')
    risks=[]
    for piece in hold.split(80):
        a,b,probs=forecast(data,piece)
        desired=data[-1][2][piece]
        for j,index in enumerate(piece.tolist()):
            risks.append((rows[index][0],float((probs[j]-desired[j]).abs().max())))
    q=quantile(risks)
    del data
    sample=public('acts')
    larger=arrays('public')
    outputs=[]
    for part in torch.arange(len(sample)).split(80):
        a,b,p=forecast(larger,part)
        for j,index in enumerate(part.tolist()):
            seq,num,*_=sample[index]
            outputs.append(event_record(a[j],b[j],p[j],num,len(seq),q['threshold']))
    trained={tuple(r[0])for i,r in enumerate(rows) if fit[i]}
    common=[i for i,v in enumerate(sample)if tuple(v[0])in trained]
    save('binder-'+mode,'acts',outputs,dict(overlap=common,quantile=q,
           snapshots=[sha(ROOT/f'signed-{mode}-{seed}.json') for seed in seeds]))
if __name__=='__main__':
    assert __debug__
    for cmd in sys.argv[1:]:
        action,mode=cmd.split('-')
        assert mode in ('local','semantic','combined','scope')
        {'train':fit,'forecast':infer}[action](mode)
