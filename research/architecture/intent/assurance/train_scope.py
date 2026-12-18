from features import *
from scopes import examples
from collections import Counter

class Explicit(nn.Module):
    """The extra head only sees whether an acceptance condition is specified."""
    def __init__(self):
        super().__init__()
        self.body=nn.Sequential(nn.Dropout(.16),nn.Linear(768,80),nn.GELU(),nn.Dropout(.24))
        self.attend=nn.Linear(80,5)
        self.value=nn.Linear(80,5)
    def forward(self,x,valid):
        v=self.body(x*16)
        weights=self.attend(v).masked_fill(~valid[:,:,None],-1e5).softmax(1)
        return (weights*self.value(v)).sum(1)

def train():
    rows=examples()
    print(len(rows),Counter(k for k,t in rows))
    assert len({tuple(words(t)) for k,t in rows})==len({(tuple(words(t)),k) for k,t in rows})
    x,mask=batch(embed([words(t) for _,t in rows]))
    y=torch.tensor([LABEL.index(k) for k,t in rows])
    models=[]
    for seed in range(5):
        torch.manual_seed(3289+seed)
        m=Explicit()
        optim=torch.optim.AdamW(m.parameters(),lr=.004)
        for epoch in range(18):
            for ix in torch.randperm(len(x)).split(96):
                z=m(x[ix],mask[ix])
                loss=F.cross_entropy(z[:,:4],y[ix],label_smoothing=.04)
                loss+=.4*F.binary_cross_entropy_with_logits(z[:,4],(y[ix]!=3).float()*.96+.02)
                optim.zero_grad()
                loss.backward()
                optim.step()
        models.append(m.state_dict())
        print('fit',seed,flush=True)
    torch.save(models,D/'scope.pt')
if __name__=='__main__':train()
