"""Neural inference of intended transitions from incomplete, conflicting evidence."""
import torch
from torch import nn
import torch.nn.functional as F

class Field(nn.Module):
    def __init__(self,width=24,rounds=3):
        super().__init__()
        self.rounds=rounds
        self.row=nn.Sequential(nn.Linear(6,width),nn.SiLU(),nn.Linear(width,width))
        self.mix=nn.ModuleList(nn.Sequential(nn.Linear(width*2+2,width),nn.SiLU(),nn.Linear(width,width))
                               for _ in range(rounds))
        self.update=nn.ModuleList(nn.Sequential(nn.Linear(width*2+6,width),nn.SiLU(),nn.Linear(width,width))
                                  for _ in range(rounds))
        self.read=nn.Sequential(nn.Linear(width*2,width),nn.SiLU(),nn.Linear(width,1))
    def forward(self,x,observed,feedback,q):
        # x B,N,D. A channel can be repeated over a batch of independent tasks.
        # Zero feedback is unknown. A signed value denotes the approved state.
        b,n,d=x.shape
        k=q.shape[1]
        m=feedback.abs()
        known=feedback+(1-m)*observed
        data=torch.stack([observed,feedback,m,known,feedback*observed,1-m],-1)
        h=self.row(data)
        xt=x.transpose(1,2)
        stats=torch.stack([(xt@known.unsqueeze(2)).squeeze(2)/n,
                           (xt@feedback.unsqueeze(2)).squeeze(2)/m.sum(1,keepdim=True).clamp(min=1)],-1)
        for mix,update in zip(self.mix,self.update):
            positive=xt@h/n
            shared=h.mean(1,keepdim=True).expand(-1,d,-1)
            # Antisymmetry removes arbitrary polarity of each observed feature.
            w=mix(torch.cat([positive,shared,stats],-1))-mix(torch.cat([-positive,shared,-stats],-1))
            h=h+update(torch.cat([h,x@w,data],-1))
        return self.read(torch.cat([q@w,h.mean(1,keepdim=True).expand(-1,k,-1)],-1)).squeeze(-1)
    def predict(self,x,observed,feedback,q):
        b,n,c=observed.shape
        y=self(x.repeat_interleave(c,0),observed.transpose(1,2).reshape(-1,n),
               feedback.transpose(1,2).reshape(-1,n),q.repeat_interleave(c,0))
        return y.view(b,c,-1).transpose(1,2)

def practice(b,n,d,k=8):
    # Independent random binary tables and sparse projections. No evaluation imports.
    rand=lambda *s:torch.randint(2,s)*2.-1
    x=rand(b,n+k,d)
    ids=torch.rand(b,d).argsort(1)[:,:4]
    a,c,e,g=x.gather(2,ids[:,None,:].expand(-1,n+k,-1)).unbind(2)
    a,c,e,g=[s*rand(b,1)for s in (a,c,e,g)]
    def truth():
        table=rand(b,8)
        return table.gather(1,((a+1)*2+(c+1)+(e+1)*.5).long())
    choices=torch.stack([a,(a+c-1).sign(),(a+c+1).sign(),a*c,(a+c+e).sign(),
                         torch.where(a>0,c,e),truth(),(a+c+e+g-1).sign(),truth()],1)
    desired=choices[torch.arange(b),torch.randint(choices.size(1),(b,))]
    faulty=torch.stack([-desired,a,c,torch.where(g>0,desired,-desired),truth(),rand(b,n+k)],1)
    obs=faulty[torch.arange(b),torch.randint(faulty.size(1),(b,))]
    obs=torch.where(torch.rand(b,1)<.25,desired,obs)
    seen=torch.rand(b,n)<(.28+.72*torch.rand(b,1))
    return x[:,:n],obs[:,:n],desired[:,:n]*seen,x[:,n:],desired[:,n:]
