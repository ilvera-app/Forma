"""Persistent process memories on top of a shared neural learner. Explicit CPU checkpoints."""
from .reliability import Partner
from .fast_experience import Neighborhood
from .neighbor_runtime import experiments,fast
from .world_memory import signed
from .consolidate import initialize,seed_from,consolidate
from .latent_transition import Lifted
from forma.paths import STATE,HOME,read,sha,atomic,require
import io,torch,numpy as np

def load_shared():
    p=STATE/"experience"
    d=HOME/"results/experience"
    m=Partner()
    require(sha(p/"partner.pt")==read(d/"partner.json")["sha"],"shared weights changed")
    m.load_state_dict(torch.load(p/"partner.pt",map_location="cpu",weights_only=True))
    near=Neighborhood()
    require(sha(p/"nearby.pt")==read(d/"nearby.json")["sha"],"sensor weights changed")
    near.load_state_dict(torch.load(p/"nearby.pt",map_location="cpu",weights_only=True))
    return m.eval(),near.eval()

class ExperienceStore:
    """One shared prior. Local observations carry no machine identifier into the neural model."""
    def __init__(self):
        self.shared,self.near=load_shared()
        self.worlds={}
        self.version=sha(STATE/"experience/partner.pt")

    @torch.no_grad()
    def choose(self,x,z,r,q,*,observe=None,budget=0):
        """Fixed V1 by default. Expanded mode needs a trusted, resettable external sensor."""
        x,z,r,q=[signed(v,2)[None]for v in [x,z,r,q]]
        require(x.shape[1:]==(32,12)and z.shape[1:]==(32,8)and r.shape[1:]==(32,2)and q.shape[1:]==(8,12),"packet")
        require(len(torch.unique(torch.cat([x,q],1)[0],dim=0))==40,"overlapping actions")
        require(budget in (0,96,512),"unmeasured budget")
        if budget:
            require(callable(observe),"observation source required")
            old=x[0].numpy()
            rows=experiments(old,q[0].numpy(),budget)
            outcome=signed(observe(rows.copy()),2)
            require(outcome.shape==(budget,8),"invalid readings")
            logits=fast(self.near,np.concatenate([old,rows])[None],
                        np.concatenate([z[0].numpy(),outcome.numpy()])[None],q.numpy())
            scores=self.shared.rate(z,r,logits)
        else:
            scores,logits,_=self.shared.decide(x,z,r,q)
        i=int(scores[0].argmax())
        return dict(index=i,scores=scores[0].tolist(),estimate=torch.where(logits[0,i]>0,1,-1).tolist(),extra=budget)

    def update(self,name,batches,steps=128,seed=13008):
        """Ingest verified (start, actions, end) batches in a stable sensor schema."""
        require(type(name)is str and name and type(steps)is int and steps>=0,"key or steps")
        prior=self.worlds.get(name)
        data={}if prior is None else dict(prior["evidence"])
        shape=None if prior is None else prior["shape"]
        added=0
        for start,actions,end in batches:
            x,a,y=signed(start,2),signed(actions,3),signed(end,2)
            require(x.shape==y.shape and len(a)==len(x)and a.size(1)>=2,"one final outcome per complete episode")
            spec=x.size(1),a.size(2)
            require(shape in (None,spec),"sensor schema changed")
            shape=spec
            t=a.size(1)
            row=x.clone(),a.clone(),y.clone()
            data[t]=tuple(torch.cat([u,v])for u,v in zip(data[t],row))if t in data else row
            added+=len(x)
        require(added>0,"empty update")
        episodes=[tuple(x[None]for x in data[k])for k in sorted(data)]
        count=sum(x.size(1)for x,_,_ in episodes)
        s,d=shape
        with torch.random.fork_rng(devices=[]):
            if prior is None:
                # Match training batch scale where possible and never synthesize extra labels.
                parts=count//32
                if count%32==0 and all(x.size(1)%parts==0 for x,_,_ in episodes):
                    w=initialize(self.shared.update,episodes)
                else:
                    with torch.no_grad():w=self.shared.update.adapt(episodes)
                torch.manual_seed(seed)
                net=seed_from(w,s,d)
            else:
                net=Lifted(1,s,d)
                net.load_state_dict(prior["state"])
            if steps:
                consolidate(net,episodes,steps,lambda *args:None,8954)
            require(all(bool(u.isfinite().all())for u in net.parameters()),"failed adaptation")
        self.worlds[name]=dict(shape=shape,count=count,evidence=data,state=net.state_dict())
        return count
    @torch.no_grad()
    def forecast(self,name,start,actions):
        entry=self.worlds[name]
        s,d=entry["shape"]
        x,a=signed(start,2),signed(actions,3)
        require(x.size(1)==s and a.size(2)==d and len(x)==len(a),"sensor schema changed")
        with torch.random.fork_rng(devices=[]):
            net=Lifted(1,s,d)
            net.load_state_dict(entry["state"])
        return torch.where(net(x[None],a[None])[0]>0,1.,-1.)
    def save(self,path):
        buf=io.BytesIO()
        torch.save(dict(version=self.version,worlds=self.worlds),buf)
        atomic(path,buf.getvalue())
    @classmethod
    def load(cls,path):
        obj=cls()
        data=torch.load(path,map_location="cpu",weights_only=True)
        require(data["version"]==obj.version,"different base learner")
        obj.worlds=data["worlds"]
        return obj
