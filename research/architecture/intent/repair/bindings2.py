"""Learn scope from token context, separate salience of a prototype from its identity."""
from data import *
from relations import Binder,tensorize,nn,F
import time

def controls():
    r=random.Random(82603)
    choose=r.choice
    families=[('build','compile','compilation'),('test','test','tests'),('edit','modify','modification'),
        ('speed','benchmark','benchmark'),('docs','document','documentation'),
        ('other1','paint','painting'),('other2','photograph','photo'),('other3','package','packaging'),
        ('other4','inspect','inspection'),('other5','polish','polishing'),('other6','measure','measurement'),
        ('other7','scan','scan'),('other8','label','label'),('other9','copy','copy')]
    for i in range(1600):
        names=r.sample('Acorn Beacon Delta Oak Mist Dune Leaf Cedar'.split(),3)
        f=r.randrange(3)
        task,verb,noun=choose(families)
        x='<'+verb+'>'
        n='<'+noun+'>'
        targets=r.sample(range(3),choose([1,1,1,2,3])) if i%4 else [f]
        who=names[targets[0]] if i%4 else 'this'
        if len(targets)>1:
            who=', '.join(names[j] for j in targets[:-1])+choose([' and ',' or '])+names[targets[-1]]
        positive=choose([x+' '+who,'please '+x+' '+who,'would you '+x+' '+who+'?', 'I need a '+n+' for '+who,
                         'a '+n+' of '+who+' please', 'for '+who+', do the '+n])
        negative=choose(['never '+x+' '+who,"don't "+x+' '+who,'no '+n+' for '+who,'do not '+x+' '+who+' yet',
                         'avoid the '+n+' on '+who,'skip the '+n+' of '+who,'I do not want any '+n+' for '+who])
        positive=positive.replace(' or ',' and ')
        yield names,f,positive,[(task,1,targets)]
        yield names,f,negative,[(task,2,targets)]
        sentence=choose(['last year they asked for the '+noun+' of '+who,'I did the '+noun+' of '+who+' myself',
                         'we once had to '+verb+' '+who,'the notes refer to a '+noun+' of '+who,
                         'an old instruction was "'+verb+' '+who+'"','I remember the '+noun+' of '+who,'we have a '+noun+' of '+who+' already'])
        yield names,f,sentence,[]
        other,v2,n2=choose([z for z in families if z[0]!=task])
        b=choose([k for k in range(3) if k!=targets[0]])
        side=choose(['<'+v2+'> '+names[b], 'a <'+n2+'> for '+names[b]])
        left,right=(negative,side)
        tags=[(task,2,targets),(other,1,[b])]
        if i%3==0:
            left,right=right,left
            tags.reverse()
        yield names,f,left+choose([' but ','. ', ', then ',' and '])+right,tags

def pool():
    base,vec=cache()
    add,more,ids,sha=torch.load(ROOT/'vectors.tmp',map_location='cpu',weights_only=True)
    assert sha==digest(ROOT/'data.py')
    old=[base[i] for i in ids]+add
    return old,[vec[i] for i in ids]+more

def anchors():
    # Match the role cues by similarity to training examples, no semantic labels needed.
    _,_,lib=torch.load(ROOT/'regression-vectors.tmp',map_location='cpu',weights_only=True)
    return lib

def cues(vec,bank):
    labels,lib=bank
    out=[]
    for j in range(0,len(vec),256):
        block=vec[j:j+256]
        z=torch.cat(block).float()
        lexical=z[:,0]@lib[:,0].T
        semantic=z[:,1]@lib[:,1].T
        joint=.33*lexical+.67*semantic
        scores,ids=joint.max(1)
        features=torch.stack((scores,semantic.amax(1),lexical.amax(1)),1)
        out.extend(zip(features.split([len(v) for v in block]),ids.split([len(v) for v in block])))
    return out

class Factor(Binder):
    def __init__(self):
        super().__init__()
        self.cond=nn.Linear(12,24)
        self.stack=nn.ModuleList(nn.Conv1d(88,88,5,padding=2) for _ in range(3))
    def forward(self,text,features):
        if self.training:
            text=text.masked_fill(torch.rand((*text.shape[:2],1))<.08,0)
        return super().forward(text,features)

def arrays(ex,vec,bank):
    text,item,owner,y=tensorize(ex,vec,1)
    matches=cues(vec,bank)
    cue=nn.utils.rnn.pad_sequence([m[0] for m in matches],batch_first=True)
    cue=(cue-.6)*3
    return text,torch.cat([item,cue[owner]],2),owner,y,matches

def train():
    torch.manual_seed(62587)
    extra=list(controls())
    enc=Encoder()
    tokens=[unmark(ex[2])[0] for ex in extra]
    ev=enc.embed(tokens)
    examples,vec=pool()
    examples+=extra
    vec+=ev
    counts=Counter()
    for names,j,text,tags in examples:
        ws,at=unmark(text)
        assert len(at)==len(tags)
        counts[bool(set(ws)&{n.lower() for n in names}),bool(tags)]+=1
    print(counts,flush=True)
    for name in (False,True):
        n,p=counts[name,False],counts[name,True]
        assert min(n,p)>=.2*(n+p)
    # Construct support vectors solely from the declared action descriptions.
    from evaluate_repair import bank
    support=bank(enc)
    torch.save(support,ROOT/'support2.pt')
    del enc
    text,item,owner,y,_=arrays(examples,vec,support)
    del vec,ev
    m=Factor()
    opt=torch.optim.AdamW(m.parameters(),lr=.002)
    for epoch in range(7):
        if epoch==5:opt.param_groups[0]['lr']=.0006
        hits=0
        for b in torch.randperm(len(item)).split(192):
            w=int(item[b,:,1].sum(1).max())
            logits=m(text[owner[b],:w],item[b,:w])
            gold=y[b,:w]
            loss=F.cross_entropy(logits.transpose(1,2),gold,weight=torch.tensor([1.,3.,5.]))
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(m.parameters(),3)
            opt.step()
            hits+=int(((logits.argmax(-1)==gold)|(gold==-100)).all(1).sum())
        print(epoch,round(hits/len(item),4),flush=True)
    torch.save(m.state_dict(),ROOT/'factor.pt')

if __name__=='__main__':train()
