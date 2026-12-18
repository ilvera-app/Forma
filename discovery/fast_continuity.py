"""Use observed short rollouts to decide whether an environment needs further practice."""
from .harmonic_memory import train,Harmonic,torch
from .tensor_process import TensorProcess
from .continuity import direct,Lifted,consolidate
from forma.paths import require

class FastContinuity:
    def __init__(self,ordinary,cycle,shared,context,mode):
        self.ordinary=ordinary
        self.cycle=cycle
        self.shared=shared
        self.context=context
        self.mode=mode

    @torch.no_grad()
    def forecast(self,x,a):
        require(x.shape[:2]==a.shape[:2] and len(x)==len(self.mode) and x.size(2)==6
                and a.size(2)>0 and a.size(3)==4,"episode schema")
        normal=self.ordinary(x,a)
        periodic=self.cycle(x,a)
        bound=self.shared.forecast(self.context,x,a)
        v=torch.where(self.mode[:,None,None]==1,periodic,normal)
        v=torch.where(self.mode[:,None,None]==2,bound,v)
        return torch.where(v>0,1.,-1.)

    def state(self):
        return dict(normal=self.ordinary.state_dict(),phase=self.cycle.state_dict(),shared=self.shared.state_dict(),
                    context=self.context,mode=self.mode)
    @classmethod
    def restore(cls,data):
        n=len(data["mode"])
        with torch.random.fork_rng(devices=[]):
            m=Lifted(n,6,4)
            h=Harmonic(n,6,4)
            t=TensorProcess()
            for model,name in [(m,"normal"),(h,"phase"),(t,"shared")]:
                model.load_state_dict(data[name])
                model.eval()
        return cls(m,h,t,data["context"],data["mode"])

def start(rule,shared,short,long,random):
    n=len(short[0])
    require(short[0].shape==(n,16,6) and long[0].shape==(n,16,6) and
        len(random)==4 and all(x.shape==(n,8,6) for x,a,y in random),"64 observations")
    split=lambda lo,hi:[tuple(t[:,lo:hi]for t in row)for row in random]
    fit,check=split(0,4),split(4,8)
    context=shared.compile(short,long)
    cycle=train([short,long,*fit])
    with torch.no_grad():
        match=[]
        for x,a,y in check:
            def correct(z):return ((z>0)==(y>0)).all(2)
            match.append(torch.stack([correct(cycle(x,a)),correct(shared.forecast(context,x,a))],-1))
        count=torch.cat(match,1).sum(1)
        route=torch.where(count[:,0]>=15,1,torch.where(count[:,1]>=15,2,0))
    with torch.random.fork_rng(devices=[]):
        first=direct(rule,random)
    return FastContinuity(first,cycle,shared,context,route),count

def extend(model,random):
    ids=(model.mode==0).nonzero().flatten()
    if not len(ids):return
    require(all(x.shape[0]==len(ids)and x.shape[1]==504 for x,a,y in random),"2016 random observations total")
    with torch.random.fork_rng(devices=[]):
        m=Lifted(len(ids),6,4)
        m.load_state_dict({k:(v if k=="pair"else v[ids])for k,v in model.ordinary.state_dict().items()})
        for limit in (32,128,504):
            data=[tuple(v[:,:limit]for v in row)for row in random]
            consolidate(m,data,128,lambda *a:None,8954)
        with torch.no_grad():
            for k,v in m.state_dict().items():
                if k!="pair":model.ordinary.state_dict()[k][ids]=v
