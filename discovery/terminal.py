"""Independent neural learners vectorized across environments. Endpoint supervision only."""
import torch
from torch import nn
import torch.nn.functional as F

class Dense(nn.Module):
    def __init__(self,n,a,b,scale=1.):
        super().__init__()
        self.w=nn.Parameter(torch.randn(n,a,b)*(scale/a**.5))
        self.b=nn.Parameter(torch.zeros(n,1,b))
    def forward(self,x):return x@self.w+self.b

class Terminal(nn.Module):
    def __init__(self,n,s,d,mode):
        super().__init__()
        self.mode=mode
        self.s=s
        if mode=="hidden":
            self.entry=Dense(n,s,32)
            self.move=Dense(n,32+d,32,1.3)
            self.out=Dense(n,32,s)
        else:
            self.move=Dense(n,s+d,64,1.1)
            self.out=Dense(n,64,s,1.5)
            if mode=="product":
                self.key=Dense(n,s+d,64)
                self.skip=Dense(n,s+d,s,.4)
    def forward(self,x,events):
        z=self.entry(x).tanh()if self.mode=="hidden"else x
        for a in events.unbind(2):
            u=torch.cat((z,a),2)
            v=self.move(u)
            if self.mode=="hidden":
                z=v.tanh()
                continue
            if self.mode=="product":
                logit=self.skip(u)+self.out(v*torch.sigmoid(2*self.key(u)))
            else:logit=self.out(F.silu(v))
            z=logit.tanh()
        return self.out(z)if self.mode=="hidden"else logit

def fit(data,mode,steps,seed,checkpoint):
    torch.manual_seed(seed)
    x,a,y=data[min(data)]
    net=Terminal(len(x),x.size(-1),a.size(-1),mode)
    opt=torch.optim.AdamW(net.parameters(),lr=.014)
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,steps,eta_min=.001)
    for j in range(steps):
        x,a,y=data[sorted(data)[j%len(data)]]
        ids=torch.randint(x.shape[1],(96,))
        logits=net(x[:,ids],a[:,ids])
        loss=F.softplus(-logits*y[:,ids]).mean((1,2)).sum()
        opt.zero_grad()
        loss.backward()
        opt.step()
        sched.step()
        if j+1 in (200,800,steps):checkpoint(j+1,net)
    return net.eval()
