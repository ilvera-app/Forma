"""Learn which changes in sensor context alter multiple responses simultaneously."""
from .intent_field import nn,torch,practice
class Coupled(nn.Module):
    def __init__(self):
        super().__init__()
        self.context=nn.Sequential(nn.Linear(6,24),nn.SiLU(),nn.Linear(24,12),nn.SiLU())
        self.influence=nn.Sequential(nn.Linear(36,24),nn.SiLU(),nn.Linear(24,6))
        self.select=nn.Sequential(nn.Linear(6,16),nn.SiLU(),nn.Linear(16,2))
        self.read=nn.Sequential(nn.Linear(25,32),nn.SiLU(),nn.Linear(32,16),nn.SiLU(),nn.Linear(16,1))
    def predict(self,x,obs,y,q):
        # Shared changes to the input/output covariance around each context coordinate.
        B,N,D=x.shape
        C=y.size(2)
        z=x-x.mean(1,keepdim=True)
        a=y-y.mean(1,keepdim=True)
        cor=z.transpose(1,2)@a/N
        raw=(z.transpose(1,2)@(z[:,:,:,None]*a[:,:,None,:]).flatten(2)/N).view(B,D,D,C)
        coupling=raw*cor[:,None]
        stats=torch.stack([raw.abs().mean(2),raw.abs().amax(2),raw.square().sum(2),
              cor.abs(),coupling.abs().sum(2),coupling.sum(2).abs()],-1)
        h=self.context(stats)
        h=torch.cat([h.mean(2),h.amax(2),h.amin(2)],-1)
        w=self.influence(h).softmax(1)
        sim=(q[:,None]*w.transpose(1,2)[:,:,None])@x[:,None].transpose(-1,-2)
        att=(4*sim).softmax(-1)
        # Read conditional associations from continuous attention over the evidence.
        cx=att@x[:,None]
        cy=att@y[:,None]
        r=(att@(x[:,:,:,None]*y[:,:,None,:]).flatten(2)[:,None]).view(B,6,q.size(1),D,C)
        cov=r-cx[...,None]*cy.unsqueeze(3)
        mass=att.square().sum(-1)
        feat=torch.stack([r.abs(),cov.abs(),cx.abs()[...,None].expand_as(r),
              cy.abs().unsqueeze(3).expand_as(r),mass[...,None,None].expand_as(r),cor.abs()[:,None,None].expand_as(r)],-1)
        logits,scale=self.select(feat).unbind(-1)
        beta=logits.softmax(3)
        read=(q[:,None,:,:,None]*beta*r*scale).sum(3)
        features=torch.cat([t.transpose(1,3)for t in [read,beta.amax(3),cy,r.abs().amax(3)]]+
              [y.mean(1)[:,:,None,None].expand(-1,-1,q.size(1),1)],-1)
        return self.read(features).squeeze(-1).transpose(1,2)
def examples(b,n,d,c=6,k=6):
    # Random conditional assignments with partial sharing across channels.
    rnd=lambda *s:torch.randint(2,s)*2.-1
    x=rnd(b,n+k,d)
    def data():
        return x.gather(2,torch.randint(d,(b,1,c)).expand(-1,n+k,-1))*rnd(b,1,c)
    z=data()
    for _ in range(2):
        j=torch.randint(d,(b,1,1))
        gate=x.gather(2,j.expand(-1,n+k,-1))*rnd(b,1,1)
        replace=(torch.rand(b,1,c)<torch.rand(b,1,1))&(gate>0)
        z=torch.where(replace,data(),z)
    return x[:,:n],z[:,:n],x[:,n:],z[:,n:]
