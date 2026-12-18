"""Train an isolated neural process from complete signed episodes only."""
from .terminal import torch,fit,Terminal,F
from .latent_transition import Lifted
from forma.paths import require

def checked(value,dimensions):
    t=torch.as_tensor(value,dtype=torch.float32,device="cpu").detach()
    require(t.ndim==dimensions and min(t.shape)>0 and bool((t.abs()==1).all()),"signed binary tensor required")
    return t

class ProcessModel:
    def __init__(self,states,events,mode='lifted'):
        require(mode in ('product','lifted'),'mode')
        self.mode=mode
        require(states>0 and events>0,"dimensions")
        self.states,self.events=states,events
        self.model=None
    def inputs(self,start,actions):
        x,a=checked(start,2),checked(actions,3)
        require(len(x)==len(a)and x.size(-1)==self.states and a.size(-1)==self.events,"episode shape")
        return x,a
    def train(self,episodes,steps=2000,seed=23962):
        """One (starts,actions,ends) batch per duration. No intermediate states."""
        data={}
        for start,actions,end in episodes:
            x,a=self.inputs(start,actions)
            y=checked(end,2)
            require(x.shape==y.shape and a.size(1)>=2,"one endpoint per multi-action episode")
            t=a.size(1)
            require(t not in data,"batch together episodes of equal length")
            data[t]=(x[None],a[None],y[None])
        require(data and steps>0,"empty training")
        with torch.random.fork_rng(devices=[]):
            if self.mode=="product":
                self.model=fit(data,"product",steps,seed,lambda *_:None)
            else:
                torch.manual_seed(seed)
                m=Lifted(1,self.states,self.events)
                opt=torch.optim.AdamW(m.parameters(),lr=.014)
                schedule=torch.optim.lr_scheduler.CosineAnnealingLR(opt,steps,eta_min=.001)
                for j in range(steps):
                    x,a,y=data[sorted(data)[j%len(data)]]
                    ids=torch.randint(x.shape[1],(96,))
                    loss=F.softplus(-m(x[:,ids],a[:,ids])*y[:,ids]).mean()
                    opt.zero_grad()
                    loss.backward()
                    opt.step()
                    schedule.step()
                self.model=m.eval()
        return self
    @torch.inference_mode()
    def predict(self,start,actions):
        require(self.model is not None,"no training evidence")
        x,a=self.inputs(start,actions)
        score=self.model(x[None],a[None])[0]
        return torch.where(score>0,1.,-1.)
    def export(self):
        require(self.model is not None,"no training evidence")
        return dict(mode=self.mode,states=self.states,events=self.events,weights={k:v.detach().clone()for k,v in self.model.state_dict().items()})
    @classmethod
    def restore(cls,data):
        obj=cls(data["states"],data["events"],data["mode"])
        with torch.random.fork_rng(devices=[]):
            obj.model=Lifted(1,obj.states,obj.events)if obj.mode=="lifted"else Terminal(1,obj.states,obj.events,"product")
        obj.model.load_state_dict(data["weights"])
        obj.model.eval()
        return obj
