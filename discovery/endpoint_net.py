"""Neural in-context model. Learn latent joint changes from anonymous endpoint records."""
from .terminal import torch,nn,F
class Endpoints(nn.Module):
    def __init__(self):
        super().__init__()
        self.factor=nn.Sequential(nn.Linear(10,24),nn.SiLU(),nn.Linear(24,16),nn.SiLU())
        self.context=nn.Sequential(nn.Linear(48,24),nn.SiLU(),nn.Linear(24,4))
        self.read=nn.Sequential(nn.Linear(12,24),nn.SiLU(),nn.Linear(24,12),nn.SiLU(),nn.Linear(12,2))
        self.output=nn.Sequential(nn.Linear(26,32),nn.SiLU(),nn.Linear(32,1))
    def forward(self,x,y,q):
        b,n,d=x.shape
        c=y.size(2)
        u=x-x.mean(1,keepdim=True)
        v=y-y.mean(1,keepdim=True)
        cov=u.transpose(1,2)@v/n
        raw=x.transpose(1,2)@y/n
        triple=(u.transpose(1,2)@(u[:,:,:,None]*v[:,:,None,:]).flatten(2)/n).reshape(b,d,d,c)
        rel=triple*cov[:,None]
        expand=lambda a:a.expand_as(cov)
        h=self.factor(torch.stack([cov,raw,cov.abs(),triple.abs().amax(2),triple.square().sum(2),
             rel.abs().sum(2),rel.sum(2),expand(x.mean(1)[:,:,None]),expand(y.mean(1)[:,None]),
             expand((x.transpose(1,2)@y.sum(2,keepdim=True))/n)],-1))
        weights=self.context(torch.cat([h.mean(2),h.amax(2),h.amin(2)],-1)).softmax(1)
        sim=(q[:,None]*weights.transpose(1,2)[:,:,None])@x[:,None].transpose(-1,-2)
        a=(sim*6).softmax(-1)
        sx=a@x[:,None]
        sy=a@y[:,None]
        joint=(a@(x[:,:,:,None]*y[:,:,None,:]).flatten(2)[:,None]).reshape(b,4,q.size(1),d,c)
        corr=joint-sx[...,None]*sy.unsqueeze(3)
        mass=a.square().sum(-1)
        broad=lambda z:z.expand_as(joint)
        z=torch.stack([joint,corr,corr.abs(),broad(sx[...,None]),broad(sy.unsqueeze(3)),
            broad(raw[:,None,None]),broad(cov[:,None,None]),broad(weights.transpose(1,2)[:,:,None,:,None]),
            broad(mass[...,None,None]),broad(q[:,None,:,:,None]),broad(triple.abs().amax(2)[:,None,None]),
            broad(raw.sum(2)[:,None,None,:,None])],-1)
        logit,gain=self.read(z).unbind(-1)
        p=logit.softmax(3)
        estimate=(gain*q[:,None,:,:,None]*p).sum(3)
        pooled=[estimate,p.amax(3),sy,corr.amax(3),joint.amax(3),(p*joint).sum(3)]
        extra=[y.mean(1)[:,:,None,None].expand(-1,-1,q.size(1),1),
               (x.sum(2)-y.sum(2)).abs().mean(1)[:,None,None,None].expand(-1,c,q.size(1),1)]
        return self.output(torch.cat([t.transpose(1,3)for t in pooled]+extra,-1)).squeeze(-1).transpose(1,2)

def random_episode(b,n=32,k=5,d=12,c=8):
    # Random routing networks and compositional circuits. No test operators or solutions.
    rnd=lambda *s:torch.randint(2,s)*2.-1
    x=rnd(b,n+k,d)
    order=torch.rand(b,d).argsort(1)
    inp=x.gather(2,order[:,None,:].expand(-1,n+k,-1))
    state=inp[:,:,:c]
    dense=state
    ix=torch.rand(b,1,1)
    for step in range(5):
        gate=inp[:,:,[c+step%(d-c)]]
        dst=state.gather(2,torch.rand(b,c).argsort(1)[:,None,:].expand(-1,n+k,-1))
        random_unit=inp.gather(2,torch.randint(d,(b,1,c)).expand(-1,n+k,-1))
        mapped=torch.where(torch.rand(b,1,c)<.22,random_unit,dst)
        routed=torch.where(ix<.48,dst,mapped)
        state=torch.where((gate>0)&(torch.rand(b,1,1)<.7),routed,state)
        hidden=dense.gather(2,torch.randint(c,(b,1,c)).expand(-1,n+k,-1))
        change=torch.where(torch.rand(b,1,c)<.5,hidden*random_unit,(hidden+random_unit+rnd(b,1,c)).sign())
        dense=torch.where(torch.rand(b,1,c)<.32,change,dense)
    z=torch.where(ix<.76,state,dense)
    return x[:,:n],z[:,:n],x[:,n:],z[:,n:]
