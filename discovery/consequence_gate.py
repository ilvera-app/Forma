"""Neural feedback calibration. A held-out slice of past observations predicts reliability."""
from .coupled_field import Coupled,examples,torch,nn
from .intent_metric import Metric
from .intent_field import practice
class Gate(nn.Module):
    def __init__(self):
        super().__init__()
        self.net=nn.Sequential(nn.Linear(12,24),nn.SiLU(),nn.Linear(24,12),nn.SiLU(),nn.Linear(12,1))
    def forward(self,features):
        weights=self.net(features).sigmoid().squeeze(-1)
        return weights*features[...,0]+(1-weights)*features[...,1]

class Forecast:
    def __init__(self,metric,coupled,gate):
        self.m=metric
        self.c=coupled
        self.g=gate
        self.cache=None
    def signals(self,x,y,q):
        # Calibration is independent of test outcomes and shared across an entire rollout.
        if self.cache is None or self.cache[0] is not y:
            split=x.shape[1]*3//4
            a,b,t=x[:,:split],y[:,:split],x[:,split:]
            stats=[]
            for net in (self.c,self.m):
                estimate=net.predict(a,b,b,t)
                signed=estimate*y[:,split:]
                local=signed.sigmoid().mean(1)
                ok=(signed>0).float().mean(1)
                stats.extend([local,ok,local.mean(1,keepdim=True).expand_as(ok),ok.mean(1,keepdim=True).expand_as(ok)])
            self.cache=(y,stats)
        stats=self.cache[1]
        left=self.c.predict(x,y,y,q).clamp(-12,12)
        right=self.m.predict(x,y,y,q).clamp(-12,12)
        return torch.stack([left,right,left.abs(),right.abs()]+[s[:,None].expand_as(left)for s in stats],-1)
    def predict(self,x,o,y,q):return self.g(self.signals(x,y,q))

def training_batch(b,n,d):
    x,z,q,y=examples(b,n,d)
    u=practice(b,n,d,k=6)
    # Share inputs across generic nonlinear channels.
    full=torch.cat([u[0],u[3]],1)
    w=torch.randn(b,d,6)
    active=torch.rand_like(w)<.26
    a=full@(w*active)
    alt=torch.where(a>0,1.,-1.)
    other=full.gather(2,torch.randint(d,(b,1,6)).expand(-1,n+6,-1))
    alt=torch.where(torch.rand(b,1,6)<.28,alt*other,alt)
    flag=torch.rand(b,1,1)<.5
    return tuple(torch.where(flag,left,right)for left,right in zip((x,z,q,y),(full[:,:n],alt[:,:n],full[:,n:],alt[:,n:])))
