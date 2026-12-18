"""Calibration of the temporal predictor against the previous decision model.
All inputs are demonstrated transitions and anonymous action candidates."""
from .inductive_revision import PartialMind,STATES,torch,np,require
from .process_fit import restore,D,P,practice
from .diverse_training import KINDS,practice as varied
from forma.paths import *
from concurrent.futures import ProcessPoolExecutor
from torch import nn
import torch.nn.functional as F
import io,time,secrets

class Trust(nn.Module):
    def __init__(self):
        super().__init__()
        self.net=nn.Sequential(nn.Linear(13,24),nn.SiLU(),nn.Linear(24,16),nn.SiLU(),nn.Linear(16,1))
        nn.init.zeros_(self.net[-1].weight)
        nn.init.constant_(self.net[-1].bias,-2.)
    def forward(self,stats):
        return self.net(stats).sigmoid()

class Composite(PartialMind):
    def __init__(self,calibrated=True):
        super().__init__()
        self.temporal=restore()
        self.single=restore("one")
        if calibrated:
            self.gate=Trust().eval()
            f=P/"trust.pt"
            require(sha(f)==read(D/"trust.json")["sha"],"changed")
            self.gate.load_state_dict(torch.load(f,map_location="cpu",weights_only=True))
    def infer(self,data):
        self.features=data
        result=super().infer(data)
        self.old=result["decision"]
        return result

    @torch.no_grad()
    def prepare(self,x,z,r,q,model):
        x,z,q=(torch.tensor(np.ascontiguousarray(v),dtype=torch.float32)for v in [x,z,q])
        terms,mask,meta,goals,shortcut=self.features
        old,prior=self.old
        grid=torch.tensor(STATES,dtype=torch.float32)
        new=model(model.observe(x,z),q)
        # Reuse the same identities and judgment model on both distributions.
        logits=.5*new@grid.T+(mask-1)*50
        post=logits.softmax(-1)
        prev=prior.softmax(-1)
        sparse,neural=goals.unbind(-1)
        joined=torch.cat([sparse,neural,(sparse-neural).abs()],-1)
        utility=(.75*sparse+.25*neural).prod(-1).clamp(1e-6,1-1e-6)
        value=torch.sigmoid(torch.logit(utility)+self.heads["decision"].judge(joined).squeeze(-1))
        proposed=(post*value[:,None]).sum(2)
        original=old.sigmoid()
        # Test on observations omitted from the temporal prediction context.
        withheld=model(model.observe(x[:,:24],z[:,:24]),x[:,24:])
        accuracy=(withheld*z[:,24:]>0).float().mean((1,2))
        entropy=lambda a:-(a*(a+1e-10).log()).sum(-1)/5.55
        stats=torch.stack([accuracy[:,None].expand_as(proposed),entropy(post),entropy(prev),
          post.amax(2),prev.amax(2),(post*prev).sum(2),abs(original-proposed),proposed,
          original,meta[:,:,4],meta[:,:,8],meta[:,:,0].clamp(-5,5),mask.mean(-1)],-1)
        return stats,original,proposed,prev,post

    @torch.no_grad()
    def compare(self,x,z,r,q):
        self.batch(x,z,r,q)
        arms={}
        for tag,model in [("temporal",self.temporal),("single",self.single)]:
            stats,old,new,prior,post=self.prepare(x,z,r,q,model)
            alpha=self.gate(stats).squeeze(-1)
            mixed=old+(new-old)*alpha
            state=prior+(post-prior)*alpha.unsqueeze(-1)
            arms[tag]=(mixed,state)
            if tag=="temporal":
                arms["previous"]=(old,prior)
                arms["standalone"]=(new,post)
        return arms

def sample(j):
    k,seed=j
    if k!="temporal":
        x,z,r=varied(k,seed)
        return x[:32],z[:32],r[:32],x[32:40],z[32:40],r[32:40]
    x,z,a,path=practice(seed,b=1,k=8,horizon=1)
    rng=np.random.default_rng(seed+122)
    ys=np.vstack([z[0].numpy(),path[1,0].numpy()])
    w=rng.normal(size=(8,2))*(rng.random((8,2))<.45)
    labels=np.where(ys@w>0,1,-1)
    return x[0].numpy(),ys[:32],labels[:32],np.c_[path[0,0].numpy(),a[0,0].numpy()],ys[32:],labels[32:]

def setup():
    global agent
    torch.set_num_threads(1)
    agent=Composite(False)

def block(jobs):
    x,z,r,q,target,judgment=map(np.stack,zip(*(sample(j)for j in jobs)))
    agent.batch(x,z,r,q)
    s,old,new,prev,post=agent.prepare(x,z,r,q,agent.temporal)
    truth=(target>0)@(1<<np.arange(7,-1,-1))
    take=lambda a:np.take_along_axis(a.numpy(),truth[:,:,None],axis=-1)[:,:,0]
    return s.numpy(),old.numpy(),new.numpy(),take(prev),take(post),(judgment>0).all(-1).astype(float)

def loss(m,batch):
    s,prev,new,a,b,y=batch
    weight=m(s).squeeze(-1)
    p=(prev+(new-prev)*weight).clamp(1e-6,1-1e-6)
    density=(a+(b-a)*weight).clamp_min(1e-9)
    rank=-(F.log_softmax(torch.logit(p),1)*y).sum(1)/y.sum(1).clamp_min(1)
    return F.binary_cross_entropy(p,y)+.5*rank.mean()-.12*density.log().mean(),int(y.gather(1,p.argmax(1,keepdim=True)).sum())

def train():
    start=time.perf_counter()
    torch.manual_seed(7019)
    torch.set_num_threads(2)
    settings=D/"calibration.json"
    files={f:sha(HOME/f)for f in ["discovery/process_mix.py","discovery/inductive_revision.py","discovery/diverse_training.py","results/process-v1/training.json"]}
    if not settings.exists():seal(settings,dict(files=files,seed=secrets.randbits(46),count=1440))
    p=read(settings)
    require(p["files"]==files,"changed")
    jobs=[((KINDS+["temporal"]*5)[i%15],p["seed"]+i)for i in range(p["count"])]
    with ProcessPoolExecutor(5,initializer=setup)as pool:
        chunks=list(pool.map(block,[jobs[i:i+12]for i in range(0,len(jobs),12)]))
    rows=[torch.tensor(np.concatenate(v),dtype=torch.float32)for v in zip(*chunks)]
    m=Trust()
    opt=torch.optim.AdamW(m.parameters(),lr=.004)
    log=[]
    for epoch in range(11):
        with torch.no_grad():
            l,n=loss(m,[v[1200:]for v in rows])
            log.append(dict(epoch=epoch,loss=float(l),correct=n))
        if epoch==10:break
        for ids in torch.randperm(1200).split(48):
            opt.zero_grad()
            l,_=loss(m,[v[ids]for v in rows])
            l.backward()
            opt.step()
    stream=io.BytesIO()
    torch.save(m.state_dict(),stream)
    path=P/"trust.pt"
    require(not path.exists(),"checkpoint collision")
    atomic(path,stream.getvalue())
    seal(D/"trust.json",dict(pin=sha(settings),sha=sha(path),log=log,seconds=time.perf_counter()-start))
    print(log[0],log[-1])
if __name__=="__main__":train()
