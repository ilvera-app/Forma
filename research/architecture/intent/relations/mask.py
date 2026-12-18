from transfer import *
import re

def dictionary(extra):
    rows=[(task,s) for task,sign,lines in lexicon() for s in lines]
    for name in extra:
        for line in (D/name).read_text().splitlines():
            task,*phrases=line.split('|')
            rows.extend((task,s) for s in phrases)
    aliases={}
    for task,s in rows:
        ws,idx=unmark(s)
        word=ws[idx[0]]
        aliases.setdefault(word,set()).add(task)
    return {w:list(v)[0] for w,v in aliases.items() if len(v)==1}

def prepare(examples,aliases,hide,vocab=None):
    rows=[];labels=[];metadata=[]
    for i,(items,focus,turn,supervision) in enumerate(examples):
        names=[s.casefold() for s in items]
        ws,at=unmark(turn) if supervision is not None else (words(turn),[])
        for j in range(len(names)):
            row=[]
            y=[0]*len(ws)
            for loc,(_,stance,targets) in zip(at,supervision or []):
                if j in targets:y[loc]=stance
            for k,w in enumerate(ws):
                token=w
                possible=w in aliases and w not in names
                if w in names:token='ITEM' if w==names[j] else 'ELSE'
                elif possible and hide:token='ACTION'
                row.append((token,int(possible),int(j==focus)))
            rows.append(row);labels.append(y);metadata.append((i,j,ws))
    if vocab is None:vocab={w:j+2 for j,w in enumerate(sorted(set(w for row in rows for w,_,_ in row)))}
    x=np.zeros((len(rows),max(map(len,rows)),3),dtype='int64')
    y=np.full(x.shape[:2],-100,dtype='int64')
    for j,row in enumerate(rows):
        x[j,:len(row)]=[(vocab.get(w,1),p,f) for w,p,f in row]
        y[j,:len(row)]=labels[j]
    return torch.tensor(x),torch.tensor(y),metadata,vocab

class Syntax(nn.Module):
    def __init__(self,n):
        super().__init__()
        self.lookup=nn.Embedding(n+2,32,padding_idx=0)
        self.context=nn.Linear(2,16)
        self.conv=nn.ModuleList([nn.Conv1d(48,48,5,padding=2) for _ in range(4)])
        self.last=nn.Linear(48,3)
    def forward(self,x):
        tok=x[:,:,0]
        h=torch.cat([self.lookup(tok),self.context(x[:,:,1:].float())],-1).transpose(1,2)
        mask=(tok!=0).unsqueeze(1)
        h=h*mask
        for c in self.conv:h=F.gelu(h+c(h))*mask
        return self.last(h.transpose(1,2))

def train_syntax(hide):
    torch.manual_seed(4407)
    x,y,_,vocab=prepare(training(),dictionary([]),hide)
    model=Syntax(len(vocab))
    opt=torch.optim.AdamW(model.parameters(),lr=.004)
    for epoch in range(8):
        for b in torch.randperm(len(x)).split(192):
            w=int((y[b]>=0).sum(1).max())
            logits=model(x[b,:w])
            loss=F.cross_entropy(logits.transpose(1,2),y[b,:w],weight=torch.tensor([1.,3.,3.]))
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),3)
            opt.step()
    torch.save(dict(state=model.state_dict(),vocab=vocab),D/f'syntax{int(hide)}.pt')
    return model.eval(),vocab

@torch.no_grad()
def bind(net,hide,ex,aliases):
    model,vocab=net
    x,y,meta,_=prepare(ex,aliases,hide,vocab)
    distribution=model(x).softmax(-1)
    output=[[] for _ in ex]
    for b,(i,j,ws) in enumerate(meta):
        for k,w in enumerate(ws):
            pol=int(distribution[b,k].argmax())
            if pol and x[b,k,1]:output[i].append([j,aliases[w],pol,k])
    return output

def renamed(net,ex,aliases):
    trans={word:'symbol'+str(i) for i,word in enumerate(aliases)}
    new={trans[k]:v for k,v in aliases.items()}
    turns=[]
    for items,f,t,_ in ex:
        it=['part'+str(j) for j in range(len(items))]
        replacements={**trans,**dict(zip(map(str.casefold,items),it))}
        turns.append((it,f,' '.join(replacements.get(w,w) for w in words(t)),None))
    return bind(net,True,turns,new)

def cases(file):
    samples=[];gold=[];groups=[]
    for line in (D/file).read_text().splitlines():
        group,f,a,t=line.split('|')
        names=['Pine','Elm'] if file=='mask.txt' else ['Raven','Lily']+(['Echo'] if group=='three' else [])
        samples.append((names,int(f),t,None));gold.append(set(a.split()));groups.append(group)
    return samples,gold,groups

def main():
    for path in ('frozen.txt','follow.txt','mask.sha256'):
        for line in (D/path).read_text(encoding='utf-8-sig').splitlines():
            name,sha=line.split()
            assert digest((D/name).read_bytes())==sha.lower()
    nets=[train_syntax(h) for h in (True,False)]
    enc=Encoder()
    a=cases('mask.txt')
    assert Counter(a[2])==dict(new=16,known=8,none=4,paraphrase=4)
    turns={};scores={}
    for part,(ex,gold,groups),cards in [('fresh',a,['cards.txt']),('initial',examples(),['support.txt']),('follow',cases('transfer.txt'),['support.txt','extra.txt'])]:
        aliases=dictionary(cards)
        pred={'masked':bind(nets[0],True,ex,aliases),'visible':bind(nets[1],False,ex,aliases)}
        assert renamed(nets[0],ex,aliases)==pred['masked']
        if part=='fresh':
            names,lib=bank_for(enc,0)
            for line in (D/'cards.txt').read_text().splitlines():
                task,*phrases=line.split('|')
                cards0=[unmark(w.replace('@',s)) for s in phrases for w in ('@','please @ for Atlas','on Beacon @','do not @')]
                vec=enc.embed([t for t,_ in cards0])
                lib=torch.cat([lib,torch.stack([v[k[0]] for (_,k),v in zip(cards0,vec)]).float()])
                names.extend([task]*len(cards0))
            pred['original']=read(ex,enc.embed([words(s) for _,_,s,_ in ex]),(names,lib),1)
        turns[part]=pred
        scores[part]={k:grades(p,gold,groups) for k,p in pred.items()}
        for name,r in scores[part].items():print(part,name,{k:v['exact'] for k,v in r.items()},'reversals',sum(v.get('reversed',0) for v in r.values()),flush=True)
    s=scores['fresh']
    scores['passed']=s['masked']['new']['exact']>=max(12,s['original']['new']['exact']+4) and not any(g.get('reversed') for g in s['masked'].values())
    (D/'mask-results.json').write_text(json.dumps(scores,indent=2))
    (D/'mask-edges.json').write_bytes(encode(turns))
if __name__=='__main__':main()
