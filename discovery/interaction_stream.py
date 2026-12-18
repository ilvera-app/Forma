"""Train transferable interactions between anonymous channels from completed observations."""
from .plastic_foundation import Plastic,torch,require,accuracy,copy
from .continual_core import nn

class Interaction(nn.Module):
    """Attention over a symmetric second-moment tensor. No variable or environment IDs."""
    def __init__(self):
        super().__init__()
        self.scale=nn.Parameter(torch.tensor([.6,1.4,2.,2.8]))
        self.adjust=nn.Sequential(nn.Linear(6,16),nn.SiLU(),nn.Linear(16,4))
        self.readout=nn.Sequential(nn.Linear(27,48),nn.SiLU(),nn.Linear(48,24),nn.SiLU(),nn.Linear(24,1))
        nn.init.zeros_(self.readout[-1].weight)
        nn.init.zeros_(self.readout[-1].bias)

    def forward(self,ctx,q,prior):
        x,y,gates,links,cov,raw,cross=ctx
        b,n,d=x.shape
        i,j=torch.triu_indices(d,d,1,device=x.device)
        # Second-order attention offers multiplicative connections. Its scores and
        # the correction applied to each base logit are learned across environments.
        z=x.index_select(2,i)*x.index_select(2,j)
        dot=z.transpose(1,2)@y/n
        mean=z.mean(1)[:,:,None]
        center=dot-mean*y.mean(1,keepdim=True)
        peak=raw.abs().amax(1,keepdim=True)
        bias=y.mean(1,keepdim=True)
        pair=torch.stack([dot.abs(),center.abs(),mean.abs().expand_as(dot),bias.abs().expand_as(dot),
                    peak.expand_as(dot),raw[:,i].abs()+raw[:,j].abs()],-1)
        w=(self.adjust(pair)+dot.abs()[...,None]*self.scale.exp().clamp(max=60)).softmax(1)
        t=q.index_select(2,i)*q.index_select(2,j)
        def pool(p):return (t@(w*p[...,None]).flatten(2)).reshape(*prior.shape,-1)
        def spread(p):return p.unsqueeze(1).expand(-1,q.size(1),-1,-1)
        global_info=torch.stack([dot.abs().amax(1),center.abs().amax(1),peak[:,0],bias[:,0],links.abs().amax(1)],-1)
        features=torch.cat([pool(dot),pool(center),spread(w.amax(1)),spread(w.square().sum(1)),
            spread((w*dot.abs()[...,None]).sum(1)),spread(global_info),prior[...,None],(q@raw)[...,None]],-1)
        return 5*torch.tanh(self.readout(features).squeeze(-1)/5)

def verified(packet):
    row=tuple(torch.as_tensor(v,dtype=torch.float32,device="cpu").detach().clone() for v in packet)
    require(len(row)==4 and all(t.ndim==3 and min(t.shape)>0 and bool((t.abs()==1).all())for t in row),"signed packet")
    x,z,q,y=row
    require(x.shape[:2]==z.shape[:2] and q.shape[:2]==y.shape[:2] and x.size(0)==q.size(0)
            and x.size(2)==q.size(2)>=2 and z.size(2)==y.size(2),"inconsistent shapes")
    return row

class InteractionStream(Plastic):
    """Persist evidence even on veto. Invalid transactions leave no partial evidence."""
    def __init__(self,seed=8237):
        super().__init__(seed)
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(seed)
            self.net.delta=Interaction()
        self.optimizer=torch.optim.AdamW(self.net.delta.parameters(),lr=.004)
    def advance(self,source,check):
        check=verified(check)
        bank,rng,seen=list(self.bank),self.rng.get_state(),self.seen
        try:return super().advance((verified(row) for row in source),check)
        except Exception:
            self.bank,self.seen=bank,seen
            self.rng.set_state(rng)
            raise
    @torch.no_grad()
    def choose(self,x,z,r,q):
        s=self.net.compare(x,z,r,q,{"live":self.net.delta})
        return s["live"].argmax(1)
    def observe(self,source,check,path):
        """Learn from measured support and outcome batches. Never feed unverified guesses back."""
        entry=self.advance(source,check)
        self.save(path)
        return entry
    @staticmethod
    def episodes(start,events,end):
        """Convert dense batches of observed complete episodes into the same representation."""
        x,a,y=[torch.as_tensor(v,dtype=torch.float32,device="cpu").detach() for v in (start,events,end)]
        require(x.ndim==3 and x.shape==y.shape and a.ndim==4 and x.shape[:2]==a.shape[:2]
                and a.size(2)>=2 and x.size(1)>32,"expected over 32 completed episodes")
        u=torch.cat([x,a.flatten(2)],-1)
        return verified((u[:,:32],y[:,:32],u[:,32:],y[:,32:]))
