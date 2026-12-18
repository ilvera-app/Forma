"""Neural prediction from signed moments. Dense tensor contractions, no hypothesis loop."""
from .intent_field import torch,nn,Field,practice
import torch.nn.functional as F
import functools
@functools.lru_cache(maxsize=32)
def axes(d):
    i,j,k=torch.meshgrid(*[torch.arange(d)]*3,indexing="ij")
    return torch.stack([u[i.lt(j)&j.lt(k)]for u in (i,j,k)])
class Moments(Field):
    def __init__(self):
        nn.Module.__init__(self)
        self.node=nn.Sequential(nn.Linear(10,20),nn.SiLU(),nn.Linear(20,12),nn.SiLU())
        self.pool=nn.Sequential(nn.Linear(36,24),nn.SiLU(),nn.Linear(24,8))
        self.mix=nn.Sequential(nn.Linear(27,32),nn.SiLU(),nn.Linear(32,16),nn.SiLU(),nn.Linear(16,1))
    def forward(self,x,observed,feedback,q):
        # Pure normative branch. Keep operational evidence out of the computation entirely.
        n=feedback.abs().sum(1,keepdim=True).clamp(min=1)
        d=x.size(-1)
        a,b=torch.triu_indices(d,d,1)
        i,j,k=axes(d)
        u=torch.cat([x,q],1)
        u=torch.cat([u,u[:,:,a]*u[:,:,b],u[:,:,i]*u[:,:,j]*u[:,:,k]],-1)
        v,t=u.split([x.size(1),q.size(1)],1)
        y=feedback/n
        mean=y.sum(1,keepdim=True)
        raw=(y[:,None]@v).squeeze(1)
        avg=((feedback.abs()/n)[:,None]@v).squeeze(1)
        c=raw-avg*mean
        scale=torch.where(c<0,-1.,1.)
        w=c.abs()
        slope=w*n.sqrt()
        pair=w[:,a]+w[:,b]
        three=w[:,i]+w[:,j]+w[:,k]
        group=torch.cat([w[:,:d]*0,pair,three],1)
        width=torch.cat([torch.ones_like(w[:,:d]),torch.ones_like(pair)*2,torch.ones_like(three)*3],1)
        shape=lambda r:r.expand_as(w)
        info=torch.stack([w,slope,avg*scale,raw*scale,width,group,shape(mean),shape(n.log()/4),
                          (raw.abs()-.9).relu()*10,shape(mean.abs())],2)
        h=self.node(info)
        h=torch.cat([h,h.mean(1,keepdim=True).expand_as(h),h.amax(1,keepdim=True).expand_as(h)],-1)
        logits,importance=self.pool(h).chunk(2,-1)
        weights=logits.softmax(1)
        signed=t*scale[:,None]
        proj=signed@weights
        sal=signed@(weights*importance)
        sim=(t[:,None]*weights.transpose(1,2)[:,:,None])@v[:,None].transpose(-1,-2)
        sim=sim.masked_fill(feedback[:,None,None]==0,-2.)
        att=(sim*6).softmax(-1)
        vals=(att*feedback[:,None,None]).sum(-1)
        read=torch.cat([proj,sal,vals.transpose(1,2),sim.amax(-1).transpose(1,2),
             (att*att).sum(3).transpose(1,2),weights.amax(1)[:,None].expand_as(proj),
             torch.cat([mean,n.log()/4,mean.abs()],1)[:,None].expand(-1,q.size(1),-1)],-1)
        return self.mix(read).squeeze(-1)
def varied(b,n,d):
    x,o,f,q,y=practice(b,n,d)
    u=torch.cat([x,q],1)
    # Independent random circuits and distributed decisions. Include correlated features.
    rnd=lambda *s:torch.randint(2,s)*2.-1
    def select(data):
        j=torch.randint(data.size(2),(b,1,1))
        return data.gather(2,j.expand(-1,data.size(1),-1))[:,:,0]*rnd(b,1)
    data=u
    for _ in range(5):
        a,b0=select(data),select(data)
        ix=torch.rand(b,1)
        out=torch.where(ix<.3,a*b0,torch.where(ix<.65,(a+b0+1).sign(),(a+b0-1).sign()))
        data=torch.cat([data,out[:,:,None]],-1)
    ids=torch.rand(b,d).argsort(1)[:,:3]
    product=u.gather(2,ids[:,None,:].expand(-1,u.size(1),-1)).prod(2)*rnd(b,1)
    lin=(u@torch.randn(b,d,1)).sign().squeeze(2)
    draw=torch.rand(b,1)
    full=torch.cat([f,y],1)
    label=torch.where(draw<.18,product,torch.where(draw<.42,out,torch.where(draw<.6,lin,full)))
    return x,o,label[:,:n]*f.abs(),q,label[:,n:]
