"""Support-guided relation discovery. One learned reader for all action families."""
from score import *
from relations import Binder,tensorize
import copy
def bank_for(enc,nextra):
    pairs=[(task,s) for task,sign,lines in lexicon() for s in lines]
    for name in ['support.txt','extra.txt'][:nextra]:
        for line in (D/name).read_text().splitlines():
            task,*phrases=line.split('|')
            pairs.extend((task,s) for s in phrases)
    cards=[(task,unmark(wrap.replace('@',s))) for task,s in pairs
           for wrap in ('@','please @ for Atlas','on Beacon @','do not @')]
    vec=enc.embed([t[0] for _,t in cards])
    library=torch.stack([v[t[1][0]] for (_,t),v in zip(cards,vec)]).float()
    return [task for task,t in cards],library

def match(vecs,bank):
    # Similarities to a data-defined bank, no action identifiers enter the binder.
    names,lib=bank
    out=[]
    for j in range(0,len(vecs),256):
        block=vecs[j:j+256]
        v=torch.cat(block).float()
        context=v[:,1]@lib[:,1].T
        lexical=v[:,0]@lib[:,0].T
        combined=.6*context+.4*lexical
        nearest,ids=combined.max(1)
        features=torch.stack((nearest,context.amax(1),lexical.amax(1)),1)
        out.extend(zip(features.split([len(x) for x in block]),ids.split([len(x) for x in block])))
    return out

class Dual(Binder):
    def __init__(self):
        super().__init__()
        self.proj=nn.Sequential(nn.Linear(768,64),nn.GELU(),nn.Dropout(.18))
        self.cond=nn.Linear(12,24)
    def forward(self,vec,item):
        z=self.proj(vec.float()*19.6)
        cue=item[:,:,9:]
        if self.training:cue=cue*(torch.rand_like(cue[:,:,:1])>.10)
        state=torch.cat((item[:,:,:9],cue*3),2)
        z=torch.cat((z,self.cond(state)),2).transpose(1,2)
        mask=item[:,:,1].unsqueeze(1)
        z=z*mask
        for conv in self.stack:z=F.gelu(z+conv(z))*mask
        return self.out(z.transpose(1,2))

def inputs(ex,vec,bank):
    context,item,owner,y=tensorize(ex,vec,1)
    lexical=torch.zeros_like(context)
    cues=torch.zeros((len(vec),context.shape[1],3))
    matches=match(vec,bank)
    for i,(v,(scores,_)) in enumerate(zip(vec,matches)):
        lexical[i,:len(v)]=v[:,0]
        cues[i,:len(v)]=scores
    return torch.cat((lexical,context),2),torch.cat((item,cues[owner]),2),owner,y,matches

def fit(data,blind):
    torch.manual_seed(4407)
    text,item,owner,y,_=data
    item=item.clone()
    if blind:item[:,:,9:]=0
    net=Dual()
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
        if epoch in [0,4,8]:print('blind',blind,epoch+1,correct/len(item),flush=True)
    torch.save(net.state_dict(),D/('blind.pt' if blind else 'guided.pt'))

@torch.no_grad()
def propose(ex,vec,bank,blind=False,remove=False):
    net=Dual()
    net.load_state_dict(torch.load(D/('blind.pt' if blind else 'guided.pt'),weights_only=True))
    net.eval()
    text,item,owner,y,matches=inputs(ex,vec,bank)
    if blind or remove:item[:,:,9:]=0
    score=net(text[owner],item).softmax(-1)
    out=[[] for _ in ex]
    indices=Counter()
    for b,i in enumerate(owner.tolist()):
        cues,ids=matches[i]
        for k in score[b,:len(vec[i])].argmax(1).nonzero().flatten().tolist():
            out[i].append([indices[i],bank[0][int(ids[k])],int(score[b,k].argmax()),k,float(cues[k,0]),float(score[b,k].max())])
        indices[i]+=1
    return out

if __name__=='__main__':
    ex,vec=cache()
    bank=bank_for(Encoder(),0)
    assert set(bank[0])==set(ACTIONS)
    data=inputs(ex,vec,bank)
    del vec
    for blind in [False,True]:
        t=time.perf_counter()
        fit(data,blind)
        print('seconds',time.perf_counter()-t,flush=True)
