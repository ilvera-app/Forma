"""A neural concept is a task-conditioned metric and a set of predictive directions."""
from .concept_net import *
class CachedWorld(nn.Module):
    def __init__(self,width=40,heads=6):
        super().__init__()
        self.heads=heads
        self.edge=nn.Sequential(nn.Linear(6,16),nn.SiLU(),nn.Linear(16,12),nn.SiLU())
        self.encoder=nn.Sequential(nn.Linear(32,width),nn.SiLU(),nn.Linear(width,width),nn.SiLU())
        self.weight=nn.Sequential(nn.Linear(width*2,width),nn.SiLU(),nn.Linear(width,heads*2))
        self.pool=nn.Linear(width,8)
        self.head=nn.Sequential(nn.Linear(8+5*heads,64),nn.SiLU(),nn.Linear(64,32),nn.SiLU(),nn.Linear(32,1))
    def form(self,x,y):
        b,n,d=x.shape
        # Contrast with the local mean removes spurious evidence from fixed columns.
        v=y.mean(1,keepdim=True)
        a=x.mean(1)
        z=x-a[:,None]
        yc=y-v
        c=(z*yc[:,:,None]).mean(1)
        scale=math.sqrt(n)
        sign=torch.where(c<0,-1.,1.)
        z=z*sign[:,None]
        pair=z.transpose(1,2).bmm(z*yc[:,:,None])/n
        co=z.transpose(1,2).bmm(z)/n
        other=c.abs().unsqueeze(1).expand(-1,d,d)
        edges=torch.stack([pair*scale,pair.abs()*scale,co,co.abs(),other,other*scale],-1)
        messages=self.edge(edges)
        bias=v.expand_as(a)
        features=torch.stack([c.abs(),c.abs()*scale,a*sign,bias,a.abs(),bias.abs(),
                              torch.full_like(a,math.log(n)/4),torch.full_like(a,math.log(d)/3)],-1)
        h=self.encoder(torch.cat([features,messages.mean(2),messages.amax(2)],-1))
        glob=h.mean(1)
        logits=self.weight(torch.cat([h,glob[:,None].expand_as(h)],-1))
        gates,lin=logits.chunk(2,-1)
        w=gates.softmax(1)
        # Each head defines a different measurement of similarity. Store the
        # transformed keys; none of these quantities depends on future queries.
        keys=x[:,None]*w.transpose(1,2)[:,:,None]
        linear=lin*sign[:,:,None]/math.sqrt(d)
        return keys,linear,y,self.pool(glob),w
    def read(self,concept,q):
        keys,lin,y,context,w=concept
        b,t,d=q.shape
        similarity=q[:,None]@keys.transpose(-1,-2)
        att=(similarity*6).softmax(-1)
        signed=(att*y[:,None,None]).sum(-1)
        peak=similarity.amax(-1)
        collision=att.square().sum(-1)
        signal=q.bmm(lin)
        out=torch.cat([signed.transpose(1,2),peak.transpose(1,2),collision.transpose(1,2),signal,
                       (q.bmm(w*lin)),context[:,None].expand(-1,t,-1)],2)
        return self.head(out).squeeze(-1)
    def forward(self,x,y,q):
        return self.read(self.form(x,y),q)
