"""Fixed-radius sensor readout. Learn to predict a missing state from recorded differences."""
import torch
from torch import nn
import torch.nn.functional as F

class Neighborhood(nn.Module):
    def __init__(self):
        super().__init__()
        self.message=nn.Sequential(nn.Linear(9,24),nn.SiLU(),nn.Linear(24,16),nn.SiLU())
        self.gate=nn.Sequential(nn.Linear(48,24),nn.SiLU(),nn.Linear(24,2))
    def forward(self,first,second):
        # first: B,D,C. second: B,D,D,C. Zero means no observation.
        present=second.abs()
        denom=present.sum(2).clamp(min=1)
        backup=(second*first[:,None]).sum(2)/denom
        agree=(second*first[:,:,None]).sum(2)/denom
        avg=first.mean(1,keepdim=True)
        other=second.mean(2)
        shared=lambda x:x.mean(2,keepdim=True).expand_as(backup)
        features=torch.stack([backup,agree,avg*first,other*first,shared(backup),
            shared(agree),shared(avg*first),shared(other*first),present.mean(2)],-1)
        h=self.message(features)
        pooled=torch.cat([h,h.mean(1,keepdim=True).expand_as(h),h.amax(1,keepdim=True).expand_as(h)],-1)
        logits,value=self.gate(pooled).unbind(-1)
        return (logits.softmax(1)*value*first).sum(1)

def practice(b=32,d=12,c=8):
    sign=lambda *s:torch.randint(2,s)*2.-1
    i,j=torch.triu_indices(d,d,1)
    changes=1-2*torch.eye(d)
    grid=torch.cat([torch.ones(1,d),changes,changes[i]*changes[j]])
    x=sign(b,1,d)*grid
    # General random compositions, independent of all benchmark implementations.
    state=x
    def select():
        return state.gather(2,torch.randint(state.size(2),(b,1,c)).expand(-1,len(grid),-1))*sign(b,1,c)
    for k in range(4):
        p,q,r=select(),select(),select()
        r=torch.where(torch.rand(b,1,1)<.45,r[:,:,:1],r)
        u=torch.rand(b,1,c)
        z=torch.where(u<.27,p*q,torch.where(u<.7,torch.where(r>0,q,p),(p+q+r).sign()))
        state=torch.cat([x,z,z],2)
    nonlinear=(x@torch.randn(b,d,c)).sign()
    y=torch.where(torch.rand(b,1,1)<.3,nonlinear,z)
    pairs=torch.zeros(b,d,d,c)
    pairs[:,i,j]=pairs[:,j,i]=y[:,d+1:]
    mask=torch.rand(b,d,d,1)<torch.rand(b,1,1,1)
    pairs*=mask|mask.transpose(1,2)
    return y[:,1:d+1],pairs,y[:,0]

def train():
    torch.set_num_threads(2)
    torch.manual_seed(91713)
    m=Neighborhood()
    opt=torch.optim.AdamW(m.parameters(),lr=.004)
    for _ in range(1500):
        first,second,truth=practice()
        logits=m(first,second)
        loss=F.softplus(-logits*truth).mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
    return m.eval()
