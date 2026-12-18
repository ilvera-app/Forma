"""Learn which words carry the requirement under changes of subject domain."""
from receipts import *
from torch import nn
import torch.nn.functional as F

class Pool(nn.Module):
    def __init__(self,width):
        super().__init__()
        self.project=nn.Sequential(nn.Dropout(.18),nn.Linear(width,64),nn.GELU(),nn.Dropout(.25))
        self.attend=nn.Linear(64,4)
        self.value=nn.Linear(64,4)
    def forward(self,x,valid):
        v=self.project(x*16)
        weights=self.attend(v).masked_fill(~valid[:,:,None],-1e5).softmax(1)
        return (weights*self.value(v)).sum(1)

def scope(train,queries,vec):
    labels=['personal','shared','timed','clarify']
    n=len(train)
    lens=torch.tensor([len(z) for z in vec])
    valid=torch.arange(lens.max())[None,:]<lens[:,None]
    X=nn.utils.rnn.pad_sequence([v.flatten(1).float() for v in vec],batch_first=True)
    y=torch.tensor([labels.index(k) for k,_ in train])
    logits=[]
    torch.set_num_threads(2)
    for seed in range(5):
        torch.manual_seed(900+seed)
        m=Pool(X.shape[-1])
        opt=torch.optim.AdamW(m.parameters(),lr=.004)
        for epoch in range(20):
            for idx in torch.randperm(n).split(64):
                loss=F.cross_entropy(m(X[idx],valid[idx]),y[idx],label_smoothing=.04)
                opt.zero_grad()
                loss.backward()
                opt.step()
        with torch.no_grad():logits.append(m.eval()(X[n:],valid[n:]))
    scores=torch.stack(logits)
    p=scores.mean(0).softmax(1)
    result={}
    for k in range(5):
        result[str(k)]=[labels[i] for i in scores[k].argmax(1)]
    result['average']=[labels[i] for i in p.argmax(1)]
    result['agreement']=[labels[i] if all(int(s.argmax())==i for s in scores[:,j]) else 'clarify' for j,i in enumerate(p.argmax(1))]
    return result

def main():
    train=[s.split('|',1) for s in (G/'training.txt').read_text().splitlines()]+list(extra())
    labels,qs=zip(*(s.split('|',1) for s in (G/'questions.txt').read_text().splitlines()))
    strings=[s for _,s in train]+list(qs)
    cache=ROOT/'scope.tmp'
    if cache.exists():
        original,vec=torch.load(cache,weights_only=True)
        assert original==strings
    else:
        enc=Encoder()
        vec=enc.embed([words(s) for s in strings])
        torch.save((strings,vec),cache)
    predicted=scope(train,qs,vec)
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        cal,card,ids=project.create(root)
        rows=project.read(root,ids)
        binding=policy.bind([(x,rows[ids[i]]) for i,x in enumerate(cal)])
        windows=[{ids[i]:rows[ids[i]] for i in seq} for seq in [[6],[9],[10],[8],[11],[7],[6,12]]]
        official={oid:project.native(root,oid) for w in windows for oid in w}
        results={k:grade(p,labels,qs,card,windows,binding,official) for k,p in predicted.items()}
        for k,r in results.items():print(k,r['counts'])
        (ROOT/'scope.json').write_text(json.dumps(results,indent=2)+'\n')

if __name__=='__main__':main()
