"""Learn which predictions are reliable using comparisons on past evidence."""
from .world_memory import WorldMemory,torch,nn
from .concept_joint import Joint
class Selector(nn.Module):
    def __init__(self):
        super().__init__()
        self.net=nn.Sequential(nn.Linear(18,24),nn.SiLU(),nn.Linear(24,16),nn.SiLU(),nn.Linear(16,3))
    def forward(self,context):
        return self.net(context).softmax(-1)
class Partner(WorldMemory):
    def __init__(self):
        super().__init__()
        self.previous=Joint()
        self.select=Selector()
    @torch.no_grad()
    def measures(self,x,z,r,q):
        # No query outcomes or domain identifiers. Both networks get the same support.
        previous,_,_,rank,_=self.previous.predict(x,z,r,q)
        h=self.encoder.encode(x,z)
        current=self.encoder.read(h,q)
        earlier=self.previous.predict(x[:,:24],z[:,:24],r[:,:24],x[:,24:32])[0]
        later=self.encoder(x[:,:24],z[:,:24],x[:,24:32])
        mean=lambda t:t.mean((1,2))
        info=[]
        for pred,check in [(previous,earlier),(current,later)]:
            info.extend([mean((z[:,24:32]*check).sigmoid()),mean((z[:,24:32]*check>0).float()),
              mean(torch.nn.functional.softplus(-z[:,24:32]*check)),mean(torch.tanh(pred*.5).abs()),
              mean(torch.tanh(pred*.5).square())])
        link=h[3].abs()
        info.extend([link.amax((1,2)),link.sum((1,2)),link.sum(2).amax(1),
             mean((previous*current>0).float()),z.mean(1).abs().mean(1),z.sum(2).std(1)*.25,
             (x.transpose(1,2)@z/len(x[0])).abs().amax(1).mean(1),h[2].amax((1,2))])
        outcomes=torch.stack([previous,current,previous],-1)
        scores=torch.stack([rank.sigmoid().prod(-1),self.rate(z,r,current),self.rate(z,r,previous)],-1)
        return torch.stack(info,1),outcomes,scores
    @torch.no_grad()
    def decide(self,x,z,r,q):
        info,effects,scores=self.measures(x,z,r,q)
        w=self.select(info)
        beliefs=(w[:,None,None]*effects).sum(-1)
        p=(w[:,None]*scores).sum(-1)
        return p,beliefs,w
