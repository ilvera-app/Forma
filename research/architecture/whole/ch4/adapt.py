"""The learned quantities are an event, its participants and signs, and uncertainty."""
from language import *

def train_split(data):
    return torch.tensor([int(batchkey(row[0])[:8],16)%10!=0 for row in data])

def spans(subwords,n):
    # Mean-pool WordPieces. Specials and padding can attend but have no direct target.
    W=F.one_hot(subwords+1,n+1).transpose(1,2)[:,1:].float()
    return W/W.sum(-1,True).clamp(min=1)

def features(roles,focus,total):
    # Participant channels equivariant under any permutation of the item manifest.
    length=roles.shape[1]
    loc=torch.arange(length)
    dist=loc[:,None]-loc[None,:]
    scale=torch.exp(-dist.abs()/4)
    left=scale*(dist>0)
    right=scale*(dist<0)
    a=torch.arange(3)[None,:,None]
    here=roles[:,None,:]==a
    other=(roles[:,None,:]>=0)&~here
    info=[(focus[:,None,None]==a).expand_as(here),here.any(-1,True).expand_as(here),(roles[:,None,:]!=-2).expand_as(here)]
    for bit in (here,other):
        info.extend([bit,(bit.float()[:,:,None]*left).amax(-1),(bit.float()[:,:,None]*right).amax(-1)])
    return torch.stack(info,-1).float(),(a<total[:,None,None])

class Late(nn.Module):
    def __init__(self,w,fixed=False):
        super().__init__()
        self.layers=nn.ParameterDict({k.replace('.','_'):nn.Parameter(v.clone(),requires_grad=not fixed) for k,v in w.items()
                                      if any(k.startswith('encoder.layer.'+str(i)+'.') for i in range(DEPTH,6))})
        self.mapping={k:k.replace('.','_') for k in w if k.replace('.','_') in self.layers}
        assert len(self.mapping)==32
    def forward(self,x,valid,word):
        x=x.float()
        raw=x
        weights={k:self.layers[v] for k,v in self.mapping.items()}
        for i in range(DEPTH,6):
            x=block(x,valid,weights,'encoder.layer.'+str(i)+'.')
        width=int(word.max())+1
        project=spans(word,width)
        h=torch.bmm(project,x+.35*raw)
        return F.normalize(h,dim=-1)*19.6,project.sum(-1)>0

class Lens(nn.Module):
    def __init__(self,w,kind,fixed=False):
        super().__init__()
        self.late=Late(w,fixed)
        self.kind=kind
        self.stem=nn.Sequential(nn.Dropout(.12),nn.Linear(384,96),nn.GELU())
        if kind=='acts':
            self.event=nn.Sequential(nn.Dropout(.1),nn.Linear(96,len(ACTIONS)+1))
            self.item=nn.Linear(9,24)
            self.fuse=nn.Linear(96+24,80)
            self.conv=nn.ModuleList(nn.Conv1d(80,80,kernel_size=5,padding=2) for _ in range(3))
            self.norms=nn.ModuleList(nn.LayerNorm(80) for _ in range(3))
            self.sign=nn.Sequential(nn.Dropout(.10),nn.Linear(80,3))
        else:
            self.query=nn.Linear(96,6)
            self.value=nn.Sequential(nn.Dropout(.1),nn.Linear(96,6*16))
            self.decode=nn.Linear(96,4)

    def forward(self,x,valid,word,refs=None):
        h,exist=self.late(x,valid,word)
        z=self.stem(h)*exist[:,:,None]
        if self.kind=='ask':
            att=self.query(z).masked_fill(~exist[:,:,None],-torch.inf).softmax(1)
            pooled=(self.value(z).unflatten(-1,(6,16))*att[:,:,:,None]).sum(1).flatten(1)
            return self.decode(pooled),att
        task=self.event(z)
        width=z.shape[1]
        f=refs[:,:,:width]
        state=self.fuse(torch.cat([z[:,None].expand(-1,3,-1,-1),self.item(f)],-1)).flatten(0,1)
        keep=exist[:,None,:,None].expand(-1,3,-1,-1).flatten(0,1)
        state=state*keep
        for conv,norm in zip(self.conv,self.norms):
            w=conv(state.transpose(1,2)).transpose(1,2)
            state=norm(state+F.gelu(w))*keep
        return task,self.sign(state).unflatten(0,(-1,3))

def tables(kind,records):
    if kind=='ask':
        width=max(len(row[1]) for row in records)
        pos=torch.arange(width)
        interval=torch.tensor([[r[2],r[2]+len(r[0])] for r in records])
        supervised=(interval[:,:1]<=pos)&(pos<interval[:,1:])
        return torch.tensor([r[3] for r in records]),supervised
    width=max(len(row[0]) for row in records)
    mentions=torch.full((len(records),width),-2,dtype=torch.long)
    target=torch.full_like(mentions,-100)
    direction=torch.full((len(records),3,width),-100,dtype=torch.long)
    effects=torch.zeros(len(records),3,len(ACTIONS),2,dtype=torch.float)
    for i,(ws,count,f,who,events) in enumerate(records):
        mentions[i,:len(ws)]=torch.tensor(who)
        target[i,:len(ws)]=0
        direction[i,:count,:len(ws)]=0
        for src,task,bindings in events:
            assert target[i,src]==0
            target[i,src]=task
            direction[i,:count,src]=torch.tensor(bindings)
            for j,d in enumerate(bindings):
                if d:effects[i,j,task-1,d-1]=1.
    focus=torch.tensor([r[2] for r in records])
    total=torch.tensor([r[1] for r in records])
    feats=[]
    for ix in torch.arange(len(records)).split(128):
        feats.append(features(mentions[ix],focus[ix],total[ix])[0])
    return target,direction,effects,torch.cat(feats),total
def input_batch(ids,table):
    width=int(table['valid'][ids].sum(-1).max())
    return tuple(table[k][ids,:width] for k in ('x','valid','word'))

def signed_probs(event,sign,who,valid):
    # Union of alternative source locations in the independent anchor approximation.
    z=event.softmax(-1)[:,:,1:]*valid[:,:,None]
    r=sign.softmax(-1)[:,:,:,1:]
    joint=z[:,None,:,:,None]*r[:,:,:,None,:]
    return (1-(1-joint).prod(2))*who[:,:,None,None]

def objective(net,idx,table,targets,ix):
    if net.kind=='ask':
        pair=torch.cat((ix,ix+len(idx)//2))
        pred,focus=net(*input_batch(idx[pair],table))
        answer,support=targets
        a,b=pred.softmax(1).chunk(2)
        distract=~support[ix,:focus.shape[1],None]
        outside=(focus[len(ix):]*distract).sum(1)
        return F.cross_entropy(pred,answer[ix].repeat(2))+.4*(a-b).square().sum(1).mean()+.5*outside.mean()
    tasks,dirs,sets,feats,count=targets
    event,sign=net(*input_batch(idx[ix],table),feats[ix])
    w=event.shape[1]
    y=tasks[ix,:w]
    binding=dirs[ix,:,:w]
    a=F.cross_entropy(event.transpose(1,2),y,weight=torch.tensor([1.]+[3.]*len(ACTIONS)))
    d=F.cross_entropy(sign.permute(0,3,1,2),binding,reduction='none')
    t=y.gt(0)[:,None,:]
    b=(d*(.08+t.float())).sum()/(binding.ne(-100)*(.08+t.float())).sum()
    present=torch.arange(3)[None,:]<count[ix,None]
    p=signed_probs(event,sign,present,y.ge(0))
    c=F.binary_cross_entropy(p.clamp(.000001,.999999),sets[ix],reduction='sum')/len(ix)
    return a+.65*b+.14*c

def checkpoint(tag,kind,mode,seed):
    return CACHE/f'{tag}-{kind}-{mode}-{seed}.safetensors'
def run(kind,mode,seed,tag='adapt',supplied=None):
    if supplied is None:records,tokens=material(kind)
    else:records,tokens=supplied
    start=time.time()
    path=checkpoint(tag,kind,mode,seed)
    summary=ROOT/f'{path.stem}.json'
    if summary.exists():
        assert sha(path)==load(summary)['weights']
        return
    verify()
    torch.manual_seed(seed)
    ids,table=cache(kind,tokens)
    targets=tables(kind,records)
    sel=train_split(records)
    train=torch.where(sel)[0]
    net=Lens(load_file(str(SENSOR/'model.safetensors')),kind,mode=='fixed')
    params=[p for name,p in net.named_parameters() if not name.startswith('late.')]
    opt=torch.optim.AdamW([{'params':params,'lr':.002},{'params':net.late.parameters(),'lr':.000035}],weight_decay=.01)
    epochs=8 if kind=='acts' else 6
    progress=[]
    for e in range(epochs):
        loss_sum=0.
        for j,ix in enumerate(train[torch.randperm(len(train))].split(64)):
            s=(e*math.ceil(len(train)/64)+j+1)/(epochs*math.ceil(len(train)/64))
            factor=min(s/.06,1.,.12+(1-s)*1.3)
            for group,rate in zip(opt.param_groups,(.002,.000035)):group['lr']=factor*rate
            opt.zero_grad(set_to_none=True)
            loss=objective(net,ids,table,targets,ix)
            assert torch.isfinite(loss)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),1.)
            opt.step()
            loss_sum+=float(loss)*len(ix)
        progress.append(loss_sum/len(train))
        print(tag,kind,mode,seed,e+1,round(progress[-1],5),round(time.time()-start,1),flush=True)
    state={k:v for k,v in net.state_dict().items() if mode!='fixed' or not k.startswith('late.')}
    temp=path.with_suffix('.partial')
    save_file(state,str(temp))
    temp.rename(path)
    put(summary,dict(kind=kind,mode=mode,seed=seed,weights=sha(path),corpus=batchkey(records),split=batchkey(train.tolist()),
                     encoder=sha(SENSOR/'model.safetensors'),training=len(train),reserve=len(records)-len(train),loss=progress,
                     code={k:sha(ROOT/k) for k in ['adapt.py','language.py','adapting.md']}))

def restore(kind,mode,seed,w,tag='adapt'):
    net=Lens(w,kind,mode=='fixed')
    path=checkpoint(tag,kind,mode,seed)
    assert sha(path)==load(ROOT/f'{path.stem}.json')['weights']
    keys=net.load_state_dict(load_file(str(path)),strict=mode!='fixed')
    assert all(mode=='fixed' and k.startswith('late.') for k in keys.missing_keys) and not keys.unexpected_keys
    return net.eval()

if __name__=='__main__':
    assert __debug__
    for arg in sys.argv[2:]:
        mode,seed=arg.split('-')
        run(sys.argv[1],mode,int(seed))
