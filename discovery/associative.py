"""Neural context encoding shared across systems. All coordinates and rows anonymous."""
from .terminal import torch,nn,F
class Associations(nn.Module):
    def __init__(self):
        super().__init__()
        self.focus=nn.Sequential(nn.Linear(13,28),nn.SiLU(),nn.Linear(28,4))
        self.map=nn.Sequential(nn.Linear(13,18),nn.SiLU(),nn.Linear(18,2))
        self.decode=nn.Sequential(nn.Linear(26,32),nn.SiLU(),nn.Linear(32,1))
    def encode(self,x,y):
        b,n,d=x.shape
        c=y.size(2)
        u=x-x.mean(1,keepdim=True)
        v=y-y.mean(1,keepdim=True)
        cov=u.transpose(1,2)@v/n
        raw=x.transpose(1,2)@y/n
        # A low-variance direction across observations can link many inputs to many effects.
        joint=torch.cat([u,v],-1)
        gram=joint.transpose(1,2)@joint/n
        proj=torch.linalg.inv(torch.eye(d+c)+gram*1000)
        links=proj[:,:d,d:]
        diag=proj.diagonal(dim1=1,dim2=2)[:,:d]
        cross=(u.transpose(1,2)@(u[:,:,:,None]*v[:,:,None,:]).flatten(2)/n).reshape(b,d,d,c)
        # Statistics of conditional and shared responses. Learn the relevance of each.
        info=torch.stack([cov.abs().amax(2),cov.square().sum(2),raw.sum(2),diag,links.abs().amax(2),
              links.sum(2),links.abs().sum(2),cross.square().sum(2).mean(2),
              cross.abs().amax(2).mean(2),(cross*cov[:,None]).abs().sum(2).mean(2),
              diag.sum(1,keepdim=True).expand_as(diag),diag.amax(1,keepdim=True).expand_as(diag),
              x.mean(1)],-1)
        gates=4*torch.sigmoid(self.focus(info)-2)
        return x,y,gates,links,cov,raw,cross.abs().amax(2)
    def read(self,ctx,q):
        x,y,gates,links,cov,raw,cross=ctx
        b,n,d=x.shape
        c=y.size(2)
        sim=(q[:,None]*gates.transpose(1,2)[:,:,None])@x[:,None].transpose(-1,-2)
        a=sim.softmax(-1)
        sx=a@x[:,None]
        sy=a@y[:,None]
        joint=(a@(x[:,:,:,None]*y[:,:,None,:]).flatten(2)[:,None]).view(b,4,q.size(1),d,c)
        corr=joint-sx[...,None]*sy.unsqueeze(3)
        mass=a.square().sum(-1)
        broad=lambda z:z.expand_as(joint)
        z=torch.stack([joint,corr,corr.abs(),broad(sx[...,None]),broad(sy.unsqueeze(3)),
            broad(raw[:,None,None]),broad(cov[:,None,None]),broad(gates.transpose(1,2)[:,:,None,:,None]),
            broad(mass[...,None,None]),broad(q[:,None,:,:,None]),broad(cross[:,None,None]),
            broad(links[:,None,None]),broad(links.sum(2)[:,None,None,:,None])],-1)
        logit,gain=self.map(z).unbind(-1)
        # Enforce no discrete assignment. A column can remain ambiguous.
        p=logit.softmax(3)
        estimate=(gain*q[:,None,:,:,None]*p).sum(3)
        pooled=[estimate,p.amax(3),sy,corr.amax(3),joint.amax(3),(p*joint).sum(3)]
        extra=[y.mean(1)[:,:,None,None].expand(-1,-1,q.size(1),1),
               (q@links).transpose(1,2).unsqueeze(-1)]
        return self.decode(torch.cat([t.transpose(1,3)for t in pooled]+extra,-1)).squeeze(-1).transpose(1,2)
    def forward(self,x,y,q):return self.read(self.encode(x,y),q)

def experiences(batch,n=32,k=5,d=12,c=8):
    # Independent random variable-width routing and logic networks.
    sign=lambda *s:torch.randint(2,s)*2.-1
    x=sign(batch,n+k,d)
    u=x.gather(2,torch.rand(batch,d).argsort(1)[:,None,:].expand_as(x))
    z=u[:,:,:c]
    kind=torch.rand(batch,1,1)
    chance=torch.rand(batch,1,1)*.65+.35
    for j in range(5):
        shuffled=z.gather(2,torch.rand(batch,c).argsort(1)[:,None,:].expand_as(z))
        random=u.gather(2,torch.randint(d,(batch,1,c)).expand_as(z))
        logic=torch.where(torch.rand(batch,1,c)<.55,random*z,(z+random+sign(batch,1,c)).sign())
        other=torch.where(kind<.6,shuffled,torch.where(torch.rand(batch,1,c)<.5,logic,shuffled))
        cond=torch.where(kind<.85,u[:,:,[c+j%(d-c)]],random)
        z=torch.where((cond>0)&(torch.rand(batch,1,1)<chance),other,z)
    return x[:,:n],z[:,:n],x[:,n:],z[:,n:]
