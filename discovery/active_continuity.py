"""Neural dynamics with a rank check on the observations and selective acquisition."""
import io
import torch
from forma.paths import require,atomic
from .spectral_encoding import Moments,fit
from .tensor_process import TensorProcess
from .pooled_endpoints import AdaptiveProcess,pool,direct,Lifted
from .continuity import consolidate

def differences(data):
    return torch.cat([torch.cat([x-y,a.sum(2),torch.full_like(x[:,:,:1],float(a.size(2)))],2)
                      for x,a,y in data],1)

def select(data,ids):
    return [tuple(t[ids] for t in row) for row in data]

def combine(left,right):
    return [tuple(torch.cat([l,r],1) for l,r in zip(a,b,strict=True)) for a,b in zip(left,right,strict=True)]

def part(data,lo,hi):
    return [tuple(t[:,lo:hi]for t in row)for row in data]

class Memory:
    """A stored ensemble of disjoint local memories. Each context uses one neural forecast."""
    def __init__(self,n,net):
        self.n=n
        self.net=net
        self.temporal=[]
        self.bound=[]
        self.slow=None
        self.spent=torch.zeros(n,dtype=torch.long)

    @torch.no_grad()
    def forecast(self,x,a):
        require(x.ndim==3 and a.ndim==4 and len(x)==self.n and a.shape[:2]==x.shape[:2]
                and x.size(2)==6 and a.size(2)>0 and a.size(3)==4,"episode dimensions")
        require(bool((x.abs()==1).all() and (a.abs()==1).all()),"signed observations")
        out=torch.empty_like(x)
        coverage=torch.zeros(self.n,dtype=torch.long)
        for ids,phase in self.temporal:
            out[ids]=phase(x[ids],a[ids])
            coverage[ids]+=1
        for ids,ctx in self.bound:
            out[ids]=self.net.forecast(ctx,x[ids],a[ids])
            coverage[ids]+=1
        if self.slow is not None:
            ids,model=self.slow
            out[ids]=model.forecast(x[ids],a[ids])
            coverage[ids]+=1
        require(bool((coverage==1).all()),"incomplete or overlapping memories")
        return torch.where(out>0,1.,-1.)

    def save(self,file):
        slow=None if self.slow is None else (self.slow[0],self.slow[1].state())
        buf=io.BytesIO()
        torch.save(dict(n=self.n,net=self.net.state_dict(),bound=self.bound,slow=slow,spent=self.spent,
                   temporal=[(ids,p.state_dict())for ids,p in self.temporal]),buf)
        atomic(file,buf.getvalue())

    @classmethod
    def load(cls,file):
        data=torch.load(file,map_location="cpu",weights_only=True)
        with torch.random.fork_rng(devices=[]):
            m=cls(data["n"],TensorProcess().eval())
            m.net.load_state_dict(data["net"])
            m.bound=data["bound"]
            m.spent=data["spent"]
            if data["slow"]is not None:
                ids,model=data["slow"]
                m.slow=ids,AdaptiveProcess.restore(model)
            for ids,s in data["temporal"]:
                p=Moments(len(ids),6,4,s["phase"].size(-1))
                p.load_state_dict(s)
                m.temporal.append((ids,p))
            return m

def fit_memory(rule,net,n,measure,matched):
    """Both sensor callbacks return signed starts, event tapes and final observations only."""
    memory=Memory(n,net)
    all_ids=torch.arange(n)
    pairs=matched(all_ids,False)
    rows=measure(all_ids,0,8)
    memory.spent+=64
    log=[]

    def route(ids,random,tails,budget):
        support=part(random,0,-2)
        test=part(random,-2,None)
        training=[*tails,*support]
        diff=differences(training)
        rank=torch.linalg.matrix_rank(diff.double())
        cycle=fit(training,width=1536)
        bound=net.compile(*tails)
        with torch.no_grad():
            scores=[]
            for x,a,y in test:
                correct=lambda v:((v>0)==(y>0)).all(2)
                scores.append(torch.stack([correct(cycle(x,a)),correct(net.forecast(bound,x,a))],-1))
            checks=torch.cat(scores,1)
            passed=checks.all(1)
            # If the linear constraints leave a direction unconstrained, the fitted
            # phases can be arbitrary along that direction, even on a validation tie.
            periodic=passed[:,0] & (rank==diff.size(2)) & (cycle.phase.abs().sum((1,2))>0)
            reversible=passed[:,1] & ~periodic
            unsure=~(periodic|reversible)
            log.append(dict(budget=budget,ids=ids.tolist(),rank=rank.tolist(),check=checks.sum(1).tolist(),
                       phase=ids[periodic].tolist(),tensor=ids[reversible].tolist()))
            if periodic.any():
                p=Moments(int(periodic.sum()),6,4,cycle.phase.size(2))
                p.phase.copy_(cycle.phase[periodic])
                memory.temporal.append((ids[periodic],p.decode()))
            if reversible.any():memory.bound.append((ids[reversible],tuple(t[reversible]for t in bound)))
            return unsure

    more=route(all_ids,rows,pairs,64)
    ids=all_ids[more]
    if not len(ids):return memory,log
    tails=select(pairs,more)
    data=combine(select(rows,more),measure(ids,8,24))
    memory.spent[ids]+=64
    more=route(ids,data,tails,128)
    ids=ids[more]
    if not len(ids):return memory,log
    tails=select(tails,more)
    data=combine(select(data,more),measure(ids,24,192))
    memory.spent[ids]+=672
    with torch.random.fork_rng(devices=[]):
        m=direct(rule,part(data,0,8))
        for end in (32,128):
            consolidate(m,part(data,0,end),128,lambda *a:None,8954)
        with torch.no_grad():
            rate=torch.stack([((m(x,a)>0)==(y>0)).all(-1).float().mean(1)
                   for x,a,y in part(data,128,192)]).mean(0)
        hard=rate<.125
        if (~hard).any():
            rest=combine(select(data,~hard),measure(ids[~hard],192,504))
            v=Lifted(int((~hard).sum()),6,4)
            v.load_state_dict({k:(w if k=="pair"else w[~hard])for k,w in m.state_dict().items()})
            consolidate(v,rest,128,lambda *a:None,8954)
            for k,t in v.state_dict().items():
                if k!="pair":m.state_dict()[k][~hard]=t
        experts=None
        if hard.any():
            short,long=combine(select(tails,hard),matched(ids[hard],True))
            experts=pool(rule,short,long,select(data,hard))
        memory.spent[ids]+=1248
        memory.slow=ids,AdaptiveProcess(m.eval(),hard.nonzero().flatten(),experts)
    log.append(dict(budget=2048,ids=ids.tolist(),hard=ids[hard].tolist()))
    return memory,log
