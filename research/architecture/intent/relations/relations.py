"""Query the tokens for each item. Output classes are absent, requested, forbidden."""
from features import *
from generate import training,lexicon,ACTIONS
from torch import nn
from torch.nn import functional as F

def tensorize(examples,encoded,which,ablate=False):
    lengths=[len(x) for x in encoded]
    total=sum(len(e[0]) for e in examples)
    width=max(lengths)
    # Store a sentence once even if it has several item queries.
    text=torch.zeros((len(encoded),width,384),dtype=torch.float16)
    item=torch.zeros((total,width,9))
    owner=torch.zeros(total,dtype=torch.long)
    labels=torch.full((total,width),-100,dtype=torch.long)
    k=0
    for i,((names,focus,turn,supervision),vec) in enumerate(zip(examples,encoded,strict=True)):
        if supervision is None:ws,anchors=words(turn),[]
        else:ws,anchors=unmark(turn)
        size=len(ws)
        assert size==len(vec) and len(anchors)==len(supervision or [])
        text[i,:size]=vec[:,which]
        mentions=[names.index(next(n for n in names if n.casefold()==w)) if w in {n.casefold() for n in names} else -1 for w in ws]
        for j in range(len(names)):
            owner[k]=i
            labels[k,:size]=0
            for anchor,(_,value,targets) in zip(anchors,supervision or []):
                if j in targets:labels[k,anchor]=value
            x=np.zeros((size,9),dtype='float32')
            x[:,0]=int(not ablate and focus==j)
            x[:,1]=1
            x[:,2]=float(j in mentions)
            for loc,target in enumerate(mentions):
                if target<0:continue
                idx=3 if target==j else 6
                x[loc,idx]=1
                dist=np.arange(size)-loc
                for direction in [1,-1]:
                    channel=idx+(1 if direction==1 else 2)
                    x[:,channel]=np.maximum(x[:,channel],np.exp(-abs(dist)/4)*(dist*direction>0))
            item[k,:size]=torch.from_numpy(x)
            k+=1
    return text,item,owner,labels

class Binder(nn.Module):
    def __init__(self):
        super().__init__()
        self.proj=nn.Sequential(nn.Linear(384,64),nn.GELU(),nn.Dropout(.12))
        self.cond=nn.Linear(9,24)
        self.stack=nn.ModuleList([nn.Conv1d(88,88,5,padding=2) for _ in range(4)])
        self.out=nn.Linear(88,3)
    def forward(self,vec,item):
        z=torch.cat((self.proj(vec.float()*19.6),self.cond(item)),2).transpose(1,2)
        mask=item[:,:,1].unsqueeze(1)
        z=z*mask
        for conv in self.stack:z=F.gelu(z+conv(z))*mask
        return self.out(z.transpose(1,2))

def train(which,examples,encoded):
    torch.manual_seed(4407)
    text,item,owner,y=tensorize(examples,encoded,which)
    net=Binder()
    opt=torch.optim.AdamW(net.parameters(),lr=.002)
    weights=torch.tensor([1.,3.,3.])
    for epoch in range(9):
        correct=0
        for b in torch.randperm(len(item)).split(128):
            w=int(item[b,:,1].sum(1).max())
            logits=net(text[owner[b],:w],item[b,:w])
            loss=F.cross_entropy(logits.transpose(1,2),y[b,:w],weight=weights)
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),3)
            opt.step()
            correct+=int(((logits.argmax(-1)==y[b,:w])|(y[b,:w]==-100)).all(1).sum())
        if epoch in [0,4,8]:print('model',which,'epoch',epoch+1,'training exact',correct/len(item),flush=True)
    torch.save(net.state_dict(),D/f'binder{which}.pt')

def cache():
    examples=training()
    saved=torch.load(D/'train-cache.pt',weights_only=True,map_location='cpu')
    assert saved['key']==hashlib.sha256(repr([unmark(e[2])[0] for e in examples]).encode()).hexdigest()
    return examples,saved['features']

def support(enc):
    # Descriptions for familiar actions come only from training. Two are new.
    phrases=[(task,s) for task,sign,lines in lexicon() for s in lines]
    for line in (D/'support.txt').read_text().splitlines():
        task,*texts=line.split('|')
        phrases.extend((task,s) for s in texts)
    cards=[(task,unmark(wrap.replace('@',s))) for task,s in phrases
           for wrap in ('@','please @ for Atlas','on Beacon @','do not @')]
    vec=enc.embed([t[0] for _,t in cards])
    library=torch.stack([v[t[1][0]] for (_,t),v in zip(cards,vec)]).float()
    return [task for task,t in cards],library

@torch.no_grad()
def read(examples,encoded,bank,which,ablate=False):
    net=Binder()
    net.load_state_dict(torch.load(D/f'binder{which}.pt',map_location='cpu',weights_only=True))
    net.eval()
    text,item,owner,_=tensorize(examples,encoded,which,ablate)
    scores=torch.cat([net(text[owner[b]],item[b]).softmax(-1) for b in torch.arange(len(item)).split(128)])
    names,library=bank
    out=[[] for _ in examples]
    for k,i in enumerate(owner.tolist()):
        entity=k-sum(len(e[0]) for e in examples[:i])
        for loc in scores[k,:len(encoded[i])].argmax(1).nonzero().flatten().tolist():
            sim=library[:,which]@text[i,loc].float()
            a=int(sim.argmax())
            out[i].append([entity,names[a],int(scores[k,loc].argmax()),loc,float(sim[a]),float(scores[k,loc].max())])
    return out

if __name__=='__main__':
    examples,encoded=cache()
    for which in [1,0]:
        t=time.perf_counter()
        train(which,examples,encoded)
        print('seconds',time.perf_counter()-t,flush=True)
