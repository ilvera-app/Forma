from constraints import ACTIONS,examples
from features import *
from collections import Counter
import random,time

class Restriction(nn.Module):
    def __init__(self):
        super().__init__()
        self.inp=nn.Sequential(nn.Dropout(.12),nn.Linear(768,64),nn.GELU())
        self.cond=nn.Linear(9,24)
        self.stack=nn.ModuleList(nn.Conv1d(88,88,5,padding=2) for _ in range(3))
        self.output=nn.Linear(88,len(ACTIONS)+1)
    def forward(self,x,item):
        z=torch.cat([self.inp(x.float()*17),self.cond(item)],2).transpose(1,2)
        mask=item[:,:,1].unsqueeze(1)
        z=z*mask
        for layer in self.stack:z=F.gelu(z+layer(z))*mask
        return self.output(z.transpose(1,2))

def arrays(samples,vec):
    _,item,owner,y=tensorize(samples,vec,1)
    text=nn.utils.rnn.pad_sequence([v.flatten(1) for v in vec],batch_first=True)
    return text,item,owner,y

def train():
    rows=list(examples())
    tokens=[unmark(r[2])[0] for r in rows]
    print('name, restrictions',Counter((bool(set(t)&{n.lower() for n in r[0]}),bool(r[3])) for t,r in zip(tokens,rows)))
    vec=embed(tokens)
    x,item,who,y=arrays(rows,vec)
    del vec
    torch.manual_seed(73001)
    model=Restriction()
    opt=torch.optim.AdamW(model.parameters(),lr=.002)
    for epoch in range(10):
        if epoch==7:opt.param_groups[0]['lr']=.0006
        correct=0
        for b in torch.randperm(len(item)).split(192):
            w=int(item[b,:,1].sum(1).max())
            gold=y[b,:w]
            out=model(x[who[b],:w],item[b,:w])
            loss=F.cross_entropy(out.transpose(1,2),gold,weight=torch.tensor([1.]+[4.]*len(ACTIONS)))
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),3)
            opt.step()
            correct+=int(((out.argmax(-1)==gold)|(gold==-100)).all(1).sum())
        print(epoch,round(correct/len(item),4),flush=True)
    torch.save(model.state_dict(),D/'veto.pt')

if __name__=='__main__':train()
