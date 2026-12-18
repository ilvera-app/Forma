"""A frozen shared learner and separate fast weights per environment."""
from .experience import Experience,torch,nn,evolve
from .associative import Associations
from .intent_metric import Metric
from forma.paths import require

def signed(v,k):
    t=torch.as_tensor(v,dtype=torch.float32,device="cpu").detach()
    require(t.ndim==k and min(t.shape)>0 and (t.abs()==1).all().item(),"signed observations")
    return t

class WorldMemory(nn.Module):
    def __init__(self):
        super().__init__()
        self.update=Experience()
        self.encoder=Associations()
        self.goals=Metric()
    @torch.no_grad()
    def learn_process(self,episodes):
        """One batch per duration. Only endpoint outcomes. Keep the resulting state separate."""
        data=[]
        for start,actions,end in episodes:
            x,a,y=signed(start,2),signed(actions,3),signed(end,2)
            require(x.shape==y.shape and len(a)==len(x)and a.size(1)>=2,"expected complete multi-action episodes")
            data.append((x[None],a[None],y[None]))
        require(data and all(x.size(2)==data[0][0].size(2)and a.size(3)==data[0][1].size(3)for x,a,_ in data),"schema")
        data.sort(key=lambda t:t[1].size(2))
        w=self.update.adapt(data)
        return dict(weights=w,states=x.size(-1),events=a.size(-1),count=sum(v[0].size(1)for v in data))
    @torch.no_grad()
    def forecast(self,context,start,actions):
        x,a=signed(start,2),signed(actions,3)
        require(len(x)==len(a)and x.size(1)==context["states"]and a.size(2)==context["events"],"schema")
        return torch.where(evolve(context["weights"],x[None],a[None])[0]>0,1.,-1.)
    @torch.no_grad()
    def encode(self,x,z,r):
        x,z,r=signed(x,3),signed(z,3),signed(r,3)
        require(x.shape[:2]==z.shape[:2]==r.shape[:2],"inconsistent context")
        return self.encoder.encode(x,z),r
    @torch.no_grad()
    def predict(self,context,q):
        ctx,r=context
        z=ctx[1]
        q=signed(q,3)
        require(q.size(0)==z.size(0)and q.size(2)==ctx[0].size(2),"inconsistent query")
        logits=self.encoder.read(ctx,q)
        return logits,self.rate(z,r,logits)
    def rate(self,z,r,v):
        return self.goals.predict(z,r,r,torch.tanh(v*.5)).sigmoid().prod(2)
    @torch.no_grad()
    def flat_update(self,x,z,q):
        start=z.new_zeros(z.shape)
        w=self.update.adapt([(start,x.unsqueeze(2),z)])
        return 2*evolve(w,z.new_zeros(len(x),q.size(1),z.size(2)),q.unsqueeze(2))
