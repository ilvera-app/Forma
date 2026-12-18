"""Cumulative neural learning from action consequences. No scores or evaluation code."""
import copy,io
import torch
from torch import nn
import torch.nn.functional as F
from .coordinate_policy import validate
from .latent_coordinates import discover,interval
from forma.paths import require,atomic

class Experience(nn.Module):
    """The basis and the sparse field predict independently from a public context."""
    def __init__(self,core,field):
        super().__init__()
        self.core=core
        self.field=field

    @torch.no_grad()
    def features(self,x,z,r,q):
        validate(x,z,r,q)
        net=self.core.prior
        info,v,p=net.measures(x,z,r,q)
        base=v[:,:,:,1]
        scores=(net.select(info)[:,None]*p).sum(2)
        old=scores.argmax(1)
        code=discover(x,z,q)
        forced=interval(code,z)
        reading=self.core.reader(code,z,base)
        signs=torch.where(reading>0,1.,-1.)
        agree=(signs==forced).all(2)
        def votes(u):
            return torch.stack([self.core.judge.predict(z,r,u),net.goals.predict(z,r,r,u)],-1)
        proposed=votes(signs)
        initial=self.core.guard(old,proposed,agree)
        cautious=self.core.guard(old,proposed,agree,0.,0.)
        new=self.field(x,z,q,base)
        neural=votes(torch.tanh(.5*new))
        quality=F.logsigmoid(neural).sum((2,3))
        best=quality.argmax(1)
        # Compare on observed records, never query outcomes.
        predicted=net.encoder(x[:,:24],z[:,:24],x[:,24:])
        alternative=self.field(x[:,:24],z[:,:24],x[:,24:],predicted)
        def evidence(u):
            m=u*z[:,24:]
            return torch.stack([(m>0).all(-1).float().mean(1),F.softplus(-m).mean((1,2)),
                (m>0).float().mean((1,2))],1)
        signal=(cautious!=old)
        target=torch.where(signal,cautious,best)
        # Once the earlier policy has established a replacement, leave it in place.
        target=torch.where(initial!=old,initial,target)
        context=torch.cat([evidence(predicted),evidence(alternative),
            torch.stack([signal.float(),agree.float().mean(1),code.initial/8,code.rank/8],1)],1)
        def action_features(index):
            def get(t):return t[torch.arange(len(x)),index]
            def summarize(u):
                l=get(u).clamp(-12,12)*.2
                return torch.cat([l.amin(1),l.amax(1)],1)
            def confidence(u):
                h=get(u).abs()
                return torch.stack([h.amin(1),h.mean(1)],1).clamp(max=10)*.2
            return torch.cat([get(scores)[:,None],get(agree)[:,None],summarize(proposed),
                              summarize(neural),confidence(reading),confidence(new)],1)
        features=torch.cat([context,action_features(initial),action_features(target)],1)
        return dict(previous=old,initial=initial,relaxed=cautious,field=best,target=target,features=features,
                    projected=reading,adaptive=new,base=base,agreement=agree)

class Trust(nn.Module):
    def __init__(self):
        super().__init__()
        self.net=nn.Sequential(nn.Linear(38,32),nn.SiLU(),nn.Linear(32,16),nn.SiLU(),nn.Linear(16,2))
    def forward(self,h):return self.net(h)

def record(values,responses):
    """The observer supplies final action judgments only once outcomes are available."""
    require(responses.shape==(len(values["features"]),8,2)and bool((responses.abs()==1).all()),"verified outcomes")
    ok=(responses>0).all(-1)
    ids=torch.arange(len(ok))
    old=ok[ids,values["initial"]]
    new=ok[ids,values["target"]]
    return (values["features"].detach().clone(),old,new,values["initial"]!=values["target"])

class Stream:
    """An always-learning student and a separately admitted shared decision policy."""
    def __init__(self,seed=612935):
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(seed)
            self.student=Trust()
        self.optimizer=torch.optim.AdamW(self.student.parameters(),lr=.004)
        self.rng=torch.Generator().manual_seed(seed)
        self.teacher=None
        self.bank=[]
        self.guards=[]
        self.log=[]
        self.seen=0
    @staticmethod
    def accept(net,h):
        if net is None:return torch.zeros(len(h),dtype=torch.bool)
        # Expected gain with a high cost for erasing a correct answer.
        good,harm=net(h).sigmoid().unbind(-1)
        return (good>.35)&(good>60*harm)
    @torch.no_grad()
    def decisions(self,values):
        accept=self.accept(self.teacher,values["features"])
        return torch.where(accept,values["target"],values["initial"])
    @staticmethod
    def combine(rows):return tuple(torch.cat(t)for t in zip(*rows,strict=True))
    def update(self,training,guard,steps=160):
        for row in [training,guard]:
            a,b,c,d=row
            require(a.shape==(len(a),38)and torch.isfinite(a).all() and len(a)>0
                    and all(v.shape==(len(a),) and v.dtype==torch.bool for v in (b,c,d)),"invalid evidence")
        self.seen+=len(training[0])
        self.bank.append(tuple(t.clone()for t in training))
        if len(self.bank)>16:self.bank.pop(int(torch.randint(16,(1,),generator=self.rng)))
        self.guards.append(tuple(t.clone()for t in guard))
        h,old,new,eligible=self.combine(self.bank)
        ids=eligible.nonzero().flatten()
        if len(ids):
            label=torch.stack([new&~old,old&~new],1).float()
            for _ in range(steps):
                chosen=ids[torch.randint(len(ids),(96,),generator=self.rng)]
                loss=F.binary_cross_entropy_with_logits(self.student(h[chosen]),label[chosen])
                self.optimizer.zero_grad()
                loss.backward()
                self.optimizer.step()
        with torch.no_grad():
            h,old,new,eligible=self.combine(self.guards)
            def judge(net):return torch.where(self.accept(net,h)&eligible,new,old)
            incumbent=judge(self.teacher)
            candidate=judge(self.student)
            gained=int((candidate&~incumbent).sum())
            lost=int((incumbent&~candidate).sum())
            if gained>0 and not lost:self.teacher=copy.deepcopy(self.student).eval()
        entry=dict(seen=self.seen,protected=len(h),gains=gained,losses=lost,
            accepted=bool(gained>0 and not lost),before=int(incumbent.sum()),after=int(judge(self.teacher).sum()))
        self.log.append(entry)
        return entry
    def save(self,file):
        buf=io.BytesIO()
        torch.save(dict(net=self.student.state_dict(),teacher=None if self.teacher is None else self.teacher.state_dict(),
            bank=self.bank,guards=self.guards,rng=self.rng.get_state(),optimizer=self.optimizer.state_dict(),
            log=self.log,seen=self.seen),buf)
        atomic(file,buf.getvalue())
    @classmethod
    def load(cls,file):
        data=torch.load(file,map_location="cpu",weights_only=True)
        s=cls()
        s.student.load_state_dict(data["net"])
        if data["teacher"] is not None:
            s.teacher=copy.deepcopy(s.student).eval()
            s.teacher.load_state_dict(data["teacher"])
        s.optimizer.load_state_dict(data["optimizer"])
        s.bank=data["bank"]
        s.guards=data["guards"]
        s.rng.set_state(data["rng"])
        s.log=data["log"]
        s.seen=data["seen"]
        return s
