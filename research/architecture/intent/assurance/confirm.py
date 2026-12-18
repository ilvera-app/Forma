"""Second, independent readout. Learn effect presence and directed anchor jointly."""
from features import *
from constraints import ACTIONS,VERBS,examples
import random,hashlib
sys.path.append(str(I/'relations'))
from generate import training

def contrasts():
    rng=random.Random(938)
    pick=rng.choice
    for i in range(1400):
        names=rng.sample('Prairie Olive Reed Spark Union North Atlas Acorn'.split(),3)
        f,a,b=rng.sample(range(3),3)
        if i%2:a,f=f,a
        k,l=rng.sample(ACTIONS,2)
        act=pick(VERBS[k]).replace('%',names[a])
        other=pick(VERBS[l]).replace('%',names[b])
        if i%7==0:
            act=pick(VERBS[k]).replace('%','it')
            a=f
        first=pick(["don't ",'do not ','never ','nobody may ','please avoid the request to '])
        phrase=pick(['please ','','now '])+act
        if i%5==0:
            yield names,f,first+act+' or '+other,[(k,2,[a]),(l,2,[b])]
        if i%4==0:
            tail=pick(['<read-only>','no <changes> please','leave it <untouched>','I want it just as it <is>',
                       'keep the source <intact>','inspection <only>','this stays <read-only>'])
            unnamed=pick(VERBS['test']).replace('%','this')
            yield names,f,unnamed+'. '+tail, [('test',1,[f]),('edit',2,[f])]
            yield names,f,tail+'. '+unnamed, [('edit',2,[f]),('test',1,[f])]
        if i%6==0:
            history=pick(['my colleague told me to ','in the old example they had to ','two years ago I had to '])
            yield names,f,history+first+act,[ (k,0,[a]) ]
        join=pick(['. ', ' but ', ' and ', ', then '])
        yield names,f,phrase+join+other,[(k,1,[a]),(l,1,[b])]
        yield names,f,phrase+join+first+other,[(k,1,[a]),(l,2,[b])]

def corpus():
    old=training()
    saved=torch.load(I/'relations/train-cache.pt',weights_only=True,map_location='cpu')
    assert saved['key']==hashlib.sha256(repr([unmark(e[2])[0] for e in old]).encode()).hexdigest()
    more,v,ids,sha0=torch.load(R/'vectors.tmp',map_location='cpu',weights_only=True)
    assert sha0==sha(R/'data.py')
    old=[old[i] for i in ids]+more
    vec=[saved['features'][i] for i in ids]+v
    take=random.Random(771).sample(range(len(old)),4000)
    return [old[i] for i in take],[vec[i] for i in take]

class Verifier(nn.Module):
    def __init__(self):
        super().__init__()
        self.body=nn.Sequential(nn.Dropout(.18),nn.Linear(384,48),nn.GELU())
        self.cond=nn.Linear(9,24)
        self.stack=nn.ModuleList(nn.Conv1d(72,72,5,padding=2) for _ in range(3))
        self.output=nn.Linear(72,1+2*len(ACTIONS))
    def forward(self,x,item):
        z=torch.cat([self.body(x.float()*19.6),self.cond(item)],2).transpose(1,2)
        mask=item[:,:,1].unsqueeze(1)
        z=z*mask
        for layer in self.stack:z=F.gelu(z+layer(z))*mask
        return self.output(z.transpose(1,2))

def train():
    rows=list(contrasts())
    for names,j,text,tags in examples():
        if tags:rows.append((names,j,text,[(k,2,targets) for k,_,targets in tags]))
    vec=embed([unmark(e[2])[0] for e in rows])
    old,v=corpus()
    rows+=old
    vec+=v
    rows=[(n,j,s,[(k,(ACTIONS.index(k)+1+(a-1)*len(ACTIONS)) if a else 0,t) for k,a,t in tags])
          for n,j,s,tags in rows]
    print('rows',len(rows),flush=True)
    text,item,owner,y=tensorize(rows,vec,1)
    del vec,v
    torch.manual_seed(710)
    net=Verifier()
    opt=torch.optim.AdamW(net.parameters(),lr=.002)
    weight=torch.tensor([1.]+[3.]*len(ACTIONS)*2)
    for epoch in range(8):
        if epoch==6:opt.param_groups[0]['lr']=.0006
        right=0
        for b in torch.randperm(len(owner)).split(192):
            w=int(item[b,:,1].sum(1).max())
            gold=y[b,:w]
            out=net(text[owner[b],:w],item[b,:w])
            local=F.cross_entropy(out.transpose(1,2),gold,weight=weight)
            delta=out[:,:,1:]-out[:,:,:1]
            peak=delta.masked_fill((gold==-100).unsqueeze(2),-1e4).amax(1)
            any_label=(gold[:,:,None]==torch.arange(1,out.shape[2])).any(1)
            loss=local+.35*F.binary_cross_entropy_with_logits(peak,any_label.float())
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),3)
            opt.step()
            right+=int(((out.argmax(-1)==gold)|(gold==-100)).all(1).sum())
        print(epoch,round(right/len(y),4),flush=True)
    torch.save(net.state_dict(),D/'confirm.pt')
if __name__=='__main__':train()
