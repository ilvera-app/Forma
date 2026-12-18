"""Learn which differences matter for a judgment, given independent verified examples."""
import torch
from torch import nn
import torch.nn.functional as F

class Judge(nn.Module):
    def __init__(self):
        super().__init__()
        self.link=nn.Sequential(nn.Linear(9,24),nn.SiLU(),nn.Linear(24,16),nn.SiLU())
        self.influence=nn.Sequential(nn.Linear(39,32),nn.SiLU(),nn.Linear(32,6))
        self.output=nn.Sequential(nn.Linear(32,32),nn.SiLU(),nn.Linear(32,16),nn.SiLU(),nn.Linear(16,1))
    def forward(self,x,r,q):
        b,n,d=x.shape
        y=r[:,:,None]
        bias=y.mean(1)
        p=x*y
        corr=p.mean(1)
        cov=corr-x.mean(1)*bias
        orient=torch.where(cov<0,-1.,1.)
        s=x*orient[:,None]
        t=q*orient[:,None]
        # Influence estimates from pairs with different judgments.
        dist=(d-s@s.mT)*.5
        flip=(r[:,:,None]!=r[:,None,:]).float()
        def delta(scale):
            w=flip*(-scale*dist).exp()
            return (w.sum(2)[:,:,None]-s*(w@s)).sum(1)*.5
        single=(flip*(dist==1))
        forced=((single.sum(2)[:,:,None]-s*(single@s)).sum(1)>0).float()
        obs=delta(1.)
        close=delta(2.)
        mu=s.mean(1)
        cross=s.mT@(s*y)/n
        center=s-mu[:,None]
        joint=center.mT@(center*(y-bias[:,None]))/n
        gram=s.mT@s/n
        def row(v):return v[:,None].expand_as(gram)
        inp=torch.stack([cross,cross.abs(),joint,joint.abs(),gram,row(cov.abs()),row(mu),row(forced),row(obs)],-1)
        edges=self.link(inp)
        stats=torch.stack([mu,cov.abs(),corr*orient,forced,obs,close,bias.expand_as(mu)],-1)
        heads=self.influence(torch.cat([stats,edges.amax(2),edges.mean(2)],-1))
        salience=(heads[:,:,:5].transpose(1,2)-2).sigmoid()*6
        score=(t[:,None]*salience[:,:,None])@s[:,None].transpose(-1,-2)
        scores=score.softmax(-1)
        weighted=(scores@y[:,None]).squeeze(-1)
        mass=scores.square().sum(-1)
        near=score.amax(-1)-salience.sum(-1,keepdim=True)
        evidence=t@salience.transpose(1,2)
        pair=((salience[:,:,None]*t[:,None])@joint[:,None]*(salience[:,:,None]*t[:,None])).sum(3)
        diffuse=(t[:,None]*salience[:,:,None]*cov.abs()[:,None,None]).sum(3)
        parts=[v.transpose(1,2)for v in (weighted,mass,near,pair,diffuse)]
        base=torch.cat([bias[:,None].expand(-1,t.size(1),-1),t@heads[:,:,5:]],-1)
        return self.output(torch.cat([*parts,evidence,base],-1)).squeeze(-1)
    def predict(self,x,r,q):
        b,n,c=r.shape
        out=self(x.repeat_interleave(c,0),r.mT.reshape(-1,n),q.repeat_interleave(c,0))
        return out.view(b,c,-1).transpose(1,2)

def random_targets(x,c=2):
    # Sparse unknown functions. No reference to the benchmark or any of its seeds.
    b,n,d=x.shape
    x=x.repeat_interleave(c,0)
    def rand(*shape):return torch.randint(2,shape)*2.-1
    selected=torch.rand(b*c,d).argsort(1)[:,:5]
    s=x.gather(2,selected[:,None,:].expand(-1,n,-1))*rand(b*c,1,5)
    k=torch.randint(2,6,(b*c,1,1))
    mask=torch.arange(5)[None,None]<k
    u=s*mask
    projection=(u*(.5+torch.rand(b*c,1,5))).sum(2)
    index=(((u>0).long())@(1<<torch.arange(5)))
    lookup=rand(b*c,32).gather(1,index)
    # Randomly parameterized trees with two to five observed coordinates.
    ids=torch.randint(5,(b*c,1,7))
    nodes=s.gather(2,ids.expand(-1,n,-1))
    left=torch.where(nodes[:,:,1]>0,nodes[:,:,3],nodes[:,:,4])
    right=torch.where(nodes[:,:,2]>0,nodes[:,:,5],nodes[:,:,6])
    response=torch.where(nodes[:,:,0]>0,left,right)
    p=torch.rand(b*c,1)
    y=torch.where(p<.44,lookup,torch.where(p<.74,response,projection.sign()))
    return (y*rand(b*c,1)).reshape(b,c,n).transpose(1,2)
