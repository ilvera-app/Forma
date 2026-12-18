"""Recurrent neural predictor with norm-preserving rotations in learned two-dimensional planes."""
from .terminal import Dense,torch,nn,F
class Phase(nn.Module):
    def __init__(self,n,s,d,width=64):
        super().__init__()
        self.register_buffer("indices",1<<torch.arange(s))
        self.embedding=nn.Parameter(torch.randn(n,2**s,width*2)*.1)
        self.command=Dense(n,d,width,1.8)
        nn.init.normal_(self.command.b,0,1.4)
    def code(self,x):
        return (x>0).long()@self.indices
    def forward(self,x,a):
        E=F.normalize(self.embedding,dim=2)
        p=E[torch.arange(len(x))[:,None],self.code(x)]
        u,v=p.chunk(2,-1)
        phase=self.command(a.sum(2))-self.command.b+self.command.b*a.size(2)
        h,k=phase.cos(),phase.sin()
        return 16*torch.cat([u*h-v*k,v*h+u*k],2)@E.transpose(1,2)
    def forecast(self,x,a):
        choice=self(x,a).argmax(-1)
        return torch.where(choice[:,:,None].bitwise_and(self.indices)>0,1.,-1.)
def train_phase(episodes,seed=943,steps=800):
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(seed)
        x,a,y=episodes[0]
        m=Phase(len(x),x.size(-1),a.size(-1))
        opt=torch.optim.AdamW(m.parameters(),lr=.018)
        sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,steps,eta_min=.0004)
        for j in range(steps):
            x,a,y=episodes[j%len(episodes)]
            ids=torch.randint(x.size(1),(128,))
            pred=m(x[:,ids],a[:,ids])
            loss=F.cross_entropy(pred.transpose(1,2),m.code(y[:,ids]),reduction="none").mean(1).sum()
            loss=loss-.25*pred.gather(2,m.code(y[:,ids])[:,:,None]).mean((1,2)).sum()
            opt.zero_grad()
            loss.backward()
            opt.step()
            sched.step()
        return m.eval()
