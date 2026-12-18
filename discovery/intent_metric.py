"""Variable interactions from agreement, contrast and conditional co-occurrence.
All channels share the same neural weights. No assignment of known causal roles."""
from .intent_field import Field,torch,nn
class Metric(Field):
    def __init__(self):
        nn.Module.__init__(self)
        self.pair=nn.Sequential(nn.Linear(6,16),nn.SiLU(),nn.Linear(16,12))
        self.encode=nn.Sequential(nn.Linear(32,32),nn.SiLU(),nn.Linear(32,32),nn.SiLU())
        self.gate=nn.Sequential(nn.Linear(64,32),nn.SiLU(),nn.Linear(32,12))
        self.output=nn.Sequential(nn.Linear(26,48),nn.SiLU(),nn.Linear(48,24),nn.SiLU(),nn.Linear(24,1))
    def forward(self,x,observed,feedback,q):
        # Causal evidence comes from approved observations. The device is a fallible cue.
        count=feedback.abs().sum(1,keepdim=True).clamp(min=1)
        p=feedback.abs()/count
        y=feedback.sum(1,keepdim=True)/count
        u=x-(x*p[:,:,None]).sum(1,keepdim=True)
        a=(u*feedback[:,:,None]).sum(1)/count
        orientation=torch.where(a<0,-1.,1.)
        s=x*orientation[:,None]
        u=u*orientation[:,None]
        c=a.abs()
        v=feedback-y*feedback.abs()
        cov=u.transpose(1,2)@(u*p[:,:,None])
        cross=u.transpose(1,2)@(u*(v/count)[:,:,None])
        pairs=torch.stack([cov,cov.abs(),cross,cross.abs(),cross*y[:,:,None],c[:,None].expand_as(cov)],-1)
        edges=self.pair(pairs)
        align=(feedback*observed).sum(1,keepdim=True)/count
        spread=lambda t:t.expand_as(c)
        node=torch.stack([c,c*count.sqrt(),(s*p[:,:,None]).sum(1),spread(y),spread(align),
                          (s*observed[:,:,None]).mean(1),spread(count.log()/4),cov.diagonal(dim1=1,dim2=2)],-1)
        h=self.encode(torch.cat([node,edges.mean(2),edges.amax(2)],-1))
        weights,slope=self.gate(torch.cat([h,h.mean(1,keepdim=True).expand_as(h)],-1)).chunk(2,-1)
        w=weights.softmax(1)
        t=q*orientation[:,None]
        sim=(t[:,None]*w.transpose(1,2)[:,:,None])@s[:,None].transpose(-1,-2)
        sim=sim.masked_fill(feedback[:,None,None]==0,-2.)
        att=(sim*6).softmax(-1)
        pred=(att*feedback[:,None,None]).sum(-1)
        v=torch.cat([pred.transpose(1,2),sim.amax(-1).transpose(1,2),t@(w*slope),t@w,
                     torch.cat([y,align],-1)[:,None].expand(-1,q.shape[1],-1)],-1)
        return self.output(v).squeeze(-1)
