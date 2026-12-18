"""Self-supervised consolidation of a shared neural effect predictor from verified episodes."""
import torch,copy,io
from torch import nn
import torch.nn.functional as F
from .reliability import Partner
from forma.paths import require,atomic,sha,read,HOME,STATE

class Residual(nn.Module):
    """Learn a context-specific correction to the original response field."""
    def __init__(self):
        super().__init__()
        self.focus=nn.Sequential(nn.Linear(10,24),nn.SiLU(),nn.Linear(24,3))
        self.align=nn.Sequential(nn.Linear(10,20),nn.SiLU(),nn.Linear(20,2))
        self.readout=nn.Sequential(nn.Linear(20,32),nn.SiLU(),nn.Linear(32,1))
        nn.init.zeros_(self.readout[-1].weight)
        nn.init.zeros_(self.readout[-1].bias)
    def forward(self,ctx,q,prior):
        x,y,gates,links,cov,raw,cross=ctx
        b,n,d=x.shape
        k,c=q.size(1),y.size(2)
        # Anonymous context. Estimate how common changes propagate through the channels.
        a=links.abs().sum(2)
        stats=torch.stack([a,links.sum(2),links.abs().amax(2),raw.sum(2),raw.amax(2),
           cov.abs().amax(2),cross.amax(2),gates.mean(2),gates.amax(2),a.mean(1,keepdim=True).expand_as(a)],-1)
        w=5*torch.sigmoid(self.focus(stats)-2)
        sim=(q[:,None]*w.transpose(1,2)[:,:,None])@x[:,None].transpose(-1,-2)
        att=sim.softmax(-1)
        sx,sy=att@x[:,None],att@y[:,None]
        v=(att@(x[:,:,:,None]*y[:,:,None,:]).flatten(2)[:,None]).reshape(b,3,k,d,c)
        strength=att.square().sum(-1)
        expand=lambda z:z.expand_as(v)
        z=torch.stack([v,v-sx[...,None]*sy.unsqueeze(3),expand(links[:,None,None]),
            expand(raw[:,None,None]),expand(cov[:,None,None]),expand(cross[:,None,None]),
            expand(strength[...,None,None]),expand(a[:,None,None,:,None]),
            expand(w.transpose(1,2)[:,:,None,:,None]),expand(q[:,None,:,:,None])],-1)
        value,score=self.align(z).unbind(-1)
        assoc=score.softmax(3)
        collision=assoc.sum(4,keepdim=True)
        adj=(score-collision.log1p()).softmax(3)
        features=[(adj*q[:,None,:,:,None]).sum(3),(value*adj).sum(3),sy,adj.amax(3),
           (adj*v).sum(3),strength[...,None].expand_as(sy)]
        extra=[prior.clamp(-10,10)[...,None],(q@links)[...,None]]
        out=self.readout(torch.cat([item.transpose(1,2).transpose(2,3)for item in features]+extra,-1))
        return 5*torch.tanh(out.squeeze(-1)/5)

class Foundation(nn.Module):
    def __init__(self):
        super().__init__()
        self.base=Partner()
        f=STATE/"experience/partner.pt"
        require(sha(f)==read(HOME/"results/experience/partner.json")["sha"],"base")
        self.base.load_state_dict(torch.load(f,map_location="cpu",weights_only=True))
        self.base.requires_grad_(False)
        self.delta=Residual()
    @torch.no_grad()
    def features(self,x,z,q):
        ctx=self.base.encoder.encode(x,z)
        return ctx,self.base.encoder.read(ctx,q)
    def forward(self,x,z,q):
        ctx,prior=self.features(x,z,q)
        return prior+self.delta(ctx,q,prior)
    @torch.no_grad()
    def compare(self,x,z,r,q,heads):
        info,effects,p=self.base.measures(x,z,r,q)
        gates=self.base.select(info)
        ctx=self.base.encoder.encode(x,z)
        prior=effects[:,:,:,1]
        scores={"previous":(p*gates[:,None]).sum(2)}
        for name,head in heads.items():
            value=self.base.rate(z,r,prior+head(ctx,q,prior))
            scores[name]=scores["previous"]+(value-p[:,:,1])*gates[:,1,None]
        return scores

def accuracy(v,y):return ((v>0)==(y>0)).all(-1)
def combine(items):return tuple(torch.cat(t)for t in zip(*items,strict=True))
class Stream:
    """Admission is determined solely by verified internal episodes. Never import an evaluator."""
    def __init__(self,seed=8237):
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(seed)
            self.net=Foundation()
        self.rng=torch.Generator().manual_seed(seed)
        self.optimizer=torch.optim.AdamW(self.net.delta.parameters(),lr=.004)
        self.bank=[]
        self.anchors=[]
        self.log=[]
        self.seen=0
    def select(self,n,limit):
        return torch.randperm(n,generator=self.rng)[:limit]
    def absorb(self,packet):
        x,z,q,y=[torch.as_tensor(t,dtype=torch.float32,device="cpu").detach().clone()for t in packet]
        require(x.ndim==3 and x.shape[:2]==z.shape[:2]and q.shape[:2]==y.shape[:2]
             and x.size(0)==q.size(0)and x.size(2)==q.size(2)and z.size(2)==y.size(2)
             and all(bool((t.abs()==1).all())for t in (x,z,q,y)),"verified binary outcomes required")
        self.seen+=len(x)
        row=(x,z,q,y)
        matches=[b for b in self.bank if all(l.shape[1:]==r.shape[1:]for l,r in zip(row,b))]
        if matches:
            old=matches[int(self.select(len(matches),1)[0])]
            ids=self.select(len(old[0]),max(1,len(x)//3))
            x,z,q,y=combine([row,tuple(t[ids]for t in old)])
        pred=self.net(x,z,q)
        loss=F.softplus(-pred*y).mean()
        self.optimizer.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(self.net.delta.parameters(),1.)
        self.optimizer.step()
        if len(self.bank)<64:self.bank.append(row)
        else:
            j=int(torch.randint(self.seen//max(len(row[0]),1)+1,(1,),generator=self.rng))
            if j<len(self.bank):self.bank[j]=row
        return float(loss.detach())
    def advance(self,source,check):
        """One autonomous proposal. Keep optimizer state only if measured retention holds."""
        before=copy.deepcopy(self.net.delta.state_dict())
        old_opt=copy.deepcopy(self.optimizer.state_dict())
        verified=self.anchors+[check]
        def measure():
            with torch.no_grad():return [self.net(x,z,q)for x,z,q,y in verified]
        old=measure()
        count=self.seen
        for batch in source:self.absorb(batch)
        new=measure()
        # Prevent any loss of a previously exact vector on the retained anchors.
        lost=sum(int((accuracy(a,t[-1])&~accuracy(b,t[-1])).sum())for a,b,t in zip(old,new,verified))
        def error(values):
            return float(torch.stack([F.softplus(-u*t[-1]).mean()for u,t in zip(values,verified)]).mean())
        pre,post=error(old),error(new)
        admit=lost==0 and post<pre
        if not admit:
            self.net.delta.load_state_dict(before)
            self.optimizer.load_state_dict(old_opt)
        self.anchors=verified
        info=dict(exposures=self.seen-count,seen=self.seen,proposed_losses=lost,old=pre,new=post,accepted=admit)
        self.log.append(info)
        return info
    def save(self,p):
        buf=io.BytesIO()
        torch.save(dict(net=self.net.state_dict(),optimizer=self.optimizer.state_dict(),rng=self.rng.get_state(),
              replay=self.bank,anchors=self.anchors,log=self.log,seen=self.seen),buf)
        atomic(p,buf.getvalue())
    @classmethod
    def load(cls,p):
        out=cls()
        data=torch.load(p,map_location="cpu",weights_only=True)
        out.net.load_state_dict(data["net"])
        out.optimizer.load_state_dict(data["optimizer"])
        out.rng.set_state(data["rng"])
        out.bank=data["replay"]
        out.anchors=data["anchors"]
        out.log=data["log"]
        out.seen=data["seen"]
        return out
