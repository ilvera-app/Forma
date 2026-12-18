"""Learn typed events and relative addresses into an ordered action history."""
from bindings2 import arrays,nn,F,pool,torch,ROOT,unmark,digest
from link_examples import training_links
import random,time

class Reader(nn.Module):
    def __init__(self):
        super().__init__()
        self.token=nn.Sequential(nn.Linear(384,40),nn.GELU(),nn.Dropout(.13))
        self.entity=nn.Linear(12,16)
        self.layers=nn.ModuleList(nn.Conv1d(56,56,5,padding=2) for _ in range(3))
        self.classes=nn.Linear(56,5)
        self.address=nn.Linear(56,3)
    def forward(self,vec,item):
        mask=item[:,:,1,None].transpose(1,2)
        x=torch.cat([self.token(vec.float()*19.6),self.entity(item)],2).transpose(1,2)*mask
        for layer in self.layers:x=F.gelu(x+layer(x))*mask
        return self.classes(x.transpose(1,2)),self.address(x.transpose(1,2))

def train():
    torch.set_num_threads(3)
    torch.manual_seed(70301)
    bank=torch.load(ROOT/'support2.pt',weights_only=True)
    sha,vec=torch.load(ROOT/'link-features.tmp',weights_only=True)
    assert sha==digest(ROOT/'link_examples.py')
    events=list(training_links())
    data=[(n,j,s,[('action',sign+(2 if ref is not None else 0),targets) for targets,sign,ref in tags]) for n,j,s,tags in events]
    old,inputs=pool()
    for i in random.Random(910).sample(range(len(old)),2100):
        data.append(old[i])
        vec.append(inputs[i])
    del inputs,old
    text,features,owner,y,align=arrays(data,vec,bank)
    # Address 0 requires a single source. 1/2 mean first/last of multiple sources.
    # An unqualified reference with zero or several sources must stay unresolved.
    addresses=torch.full_like(y,-100)
    for row,i in enumerate(owner.tolist()):
        if i>=len(events):continue
        n,j,s,tags=events[i]
        _,at=unmark(s)
        for k,(_,_,ref) in enumerate(tags):
            if ref is not None and y[row,at[k]] in (3,4):
                addresses[row,at[k]]=ref+1 if k==2 and ref>=0 else 0
    assert (addresses>=0).sum()==2400
    m=Reader()
    opt=torch.optim.AdamW(m.parameters(),lr=.002)
    weight=torch.tensor([1.,3.,4.,4.,4.])
    for epoch in range(9):
        start=time.time()
        if epoch==7:opt.param_groups[0]['lr']=.0006
        right=0
        for batch in torch.randperm(len(owner)).split(192):
            w=int(features[batch,:,1].sum(1).max())
            logits,p=m(text[owner[batch],:w],features[batch,:w])
            target=y[batch,:w]
            loss=F.cross_entropy(logits.transpose(1,2),target,weight=weight)
            selected=addresses[batch,:w]
            if (selected>=0).any():loss+=.14*F.cross_entropy(p.transpose(1,2),selected)
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(m.parameters(),3)
            opt.step()
            right+=int(((logits.argmax(-1)==target)|(target==-100)).all(1).sum())
        print(epoch,round(right/len(owner),3),round(time.time()-start,1),flush=True)
    torch.save(m.state_dict(),ROOT/'link-reader.pt')

if __name__=='__main__':train()
