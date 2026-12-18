"""Learn an interpretation of the fixed, role-conditioned representation on the old fitting set."""
from counterclaim import *
from reading import question,save,quantile,train_split
import numpy as np
from safetensors import safe_open
SEEDS=(613,1499,2707)
def packed(tag):
    cuts=load(ROOT/f'context-{tag}.json')
    texts=source(tag)
    assert cuts['source']==batchkey(texts) and cuts['extractor']==sha(ROOT/'counterclaim.py')
    files=[]
    width=0
    for name,digest in cuts['files'].items():
        loc=CACHE/('inference-'+tag)/name
        assert sha(loc)==digest
        with safe_open(str(loc),framework='pt')as f: width=max(width,f.get_slice('x').get_shape()[1])
        files.append(loc)
    table=torch.zeros(len(texts),width,384,dtype=torch.float16)
    live=torch.zeros(len(texts),width,dtype=torch.uint8)
    logits=torch.zeros(len(texts),3)
    seen=torch.zeros(len(texts))
    for loc in files:
        z=load_file(str(loc))
        ix=z['index']
        t=z['mask'].shape[1]
        table[ix,:t]=z['x']
        live[ix,:t]=z['mask'].to(torch.uint8)
        logits[ix]=z['logits']
        seen.index_add_(0,ix,torch.ones(len(ix)))
    assert (seen==1).all()
    return table,live,logits
class View(nn.Module):
    def __init__(self):
        super().__init__()
        self.stem=nn.Sequential(nn.Dropout(.13),nn.Linear(384,80),nn.GELU())
        self.side=nn.Embedding(3,80,padding_idx=0)
        self.focus=nn.Linear(80,6)
        self.value=nn.Sequential(nn.Dropout(.14),nn.Linear(80,72))
        self.pool=nn.Sequential(nn.Linear(80,32),nn.GELU())
        self.final=nn.Sequential(nn.Dropout(.12),nn.Linear(72+32+3,64),nn.GELU(),nn.Linear(64,4))
    def forward(self,v,mask,logits):
        z=self.stem(v.float()*19.6)
        focus=(self.focus(z+.2*self.side(mask.long()))).masked_fill(mask[:,:,None]==0,-torch.inf).softmax(1)
        local=(self.value(z).unflatten(-1,(6,12))*focus[:,:,:,None]).sum(1).flatten(1)
        return self.final(torch.cat((local,self.pool(z[:,0]),logits/4),1))
def subset(rows,idx):
    x,m,q=rows
    mask=m[idx]
    t=int((mask!=0).sum(1).max())
    return x[idx,:t],mask[:,:t],q[idx]

def train(mode):
    rows=packed('learning')
    varied=packed('variation')if mode=='paired'else None
    data=load(PAIRS)
    train=train_split([(words(r[1]),)for r in data])
    fit=torch.where(train)[0]
    target=torch.tensor([SCOPE.index(r[0]) for r in data])
    start=time.time()
    for seed in SEEDS:
        path=CACHE/f'view-{mode}-{seed}.safetensors'
        if path.exists():continue
        torch.manual_seed(seed)
        net=View()
        opt=torch.optim.AdamW(net.parameters(),lr=.002)
        for e in range(9):
            if e==7:opt.param_groups[0]['lr']=.0006
            net.train()
            for idx in fit[torch.randperm(len(fit))].split(96):
                pred=net(*subset(rows,idx))
                loss=F.cross_entropy(pred,target[idx])
                if varied is not None:
                    new=net(*subset(varied,idx))
                    loss=.5*loss+.5*F.cross_entropy(new,target[idx])+.3*(new.softmax(1)-pred.softmax(1)).square().sum(1).mean()
                opt.zero_grad(set_to_none=True)
                loss.backward()
                torch.nn.utils.clip_grad_norm_(net.parameters(),2)
                opt.step()
        save_file(net.state_dict(),str(path))
        print(mode,seed,float(loss.detach()),round(time.time()-start,1),flush=True)
    put(ROOT/f'view-trained-{mode}.json',dict(code=sha(ROOT/'counter_learning.py'),extract=sha(ROOT/'counterclaim.py'),
            sensor=sha(NLI/'model.safetensors'),training=sha(PAIRS),fit=len(fit),seeds=list(SEEDS),
            weights={p.name:sha(p)for p in CACHE.glob('view-'+mode+'-*.safetensors')}))

@torch.inference_mode()
def predict(mode):
    rec=load(ROOT/f'view-trained-{mode}.json')
    assert rec['code']==sha(ROOT/'counter_learning.py')and rec['training']==sha(PAIRS)
    assert rec['extract']==sha(ROOT/'counterclaim.py')and rec['sensor']==sha(NLI/'model.safetensors')
    classifiers=[]
    for seed in SEEDS:
        path=CACHE/f'view-{mode}-{seed}.safetensors'
        assert sha(path)==rec['weights'][path.name]
        net=View()
        net.load_state_dict(load_file(str(path)))
        classifiers.append(net.eval())
    def posterior(src,ix):
        blocks=[]
        for i in ix.split(96):
            inp=subset(src,i)
            blocks.append(torch.stack([c(*inp).softmax(1) for c in classifiers]).mean(0))
        return torch.cat(blocks).tolist()
    entries=load(PAIRS)
    material=[(words(x[1]),)for x in entries]
    opt=train_split(material)
    hold=torch.where(~opt)[0]
    prior=posterior(packed('learning'),hold)
    q=quantile([(material[j][0],1-p[SCOPE.index(entries[j][0])])for j,p in zip(hold,prior)])
    fit={tuple(w[0])for j,w in enumerate(material)if opt[j]}
    if mode=='paired':fit.update(tuple(words(x[2])) for j,x in enumerate(entries)if opt[j])
    inputs=source('archive')
    common=[i for i,t in enumerate(inputs) if tuple(words(t)) in fit]
    assert not common
    probs=posterior(packed('archive'),torch.arange(len(inputs)))
    save('claim-'+mode,'ask',[question(p,q['threshold']) for p in probs],dict(quantile=q,overlap=common,
        weights=sha(ROOT/f'view-trained-{mode}.json'),encoded=sha(ROOT/'context-archive.json')))
if __name__=='__main__':
    assert __debug__
    for cmd in sys.argv[1:]:
        action,mode=cmd.split('-')
        assert mode in ('plain','paired')
        {'train':train,'forecast':predict}[action](mode)
