"""Learn to trust an induced memory selectively, from future execution only."""
from .transition_memory import fit,predict
from .recurrent_practice import generate,D as ROOT,P as STATE0
from .recurrent_map import Extractor,torch,nn,np
from concurrent.futures import ProcessPoolExecutor
from forma.paths import *
import secrets,io,time,copy
import torch.nn.functional as F

P=STATE0/"experience"
D=ROOT/"experience"

class Trust(nn.Module):
    def __init__(self):
        super().__init__()
        self.net=nn.Sequential(nn.Linear(9,24),nn.SiLU(),nn.Linear(24,16),nn.SiLU(),nn.Linear(16,1))
        nn.init.zeros_(self.net[-1].weight)
        nn.init.constant_(self.net[-1].bias,-2.)
    def forward(self,data):
        old,new=data.unbind(-1)[:2]
        alpha=self.net(data[...,2:]).squeeze(-1).sigmoid()
        return (1-alpha)*old+alpha*new

def context(f,estimate,gain,peak,n):
    old=f[...,0]
    new=2*np.arctanh(np.clip(estimate,-.999,.999))
    same=lambda v:np.broadcast_to(v,old.shape)
    return np.stack([old,new,abs(old),abs(new),same(gain),same(peak),
        same(np.mean(abs(estimate),1,keepdims=True)),same(np.mean(abs(old),1,keepdims=True)),
        np.sign(old*new),same(np.log2(n)/8),f[...,17]],-1).astype("float32")

def example(seed,n):
    rng=np.random.default_rng(seed)
    x=rng.choice([-1.,1.],size=(n+16,12))
    if rng.random()<.54 and n==32:return generate(seed)
    channels=rng.integers(1,6)
    count=int(rng.integers(1,1+min(10,2**channels)))
    code=(x[:,:channels]>0)@(1<<np.arange(channels))
    cls=rng.integers(count,size=2**channels)[code]
    # Randomly shared copies, inversions, constants and interactions.
    src=rng.integers(channels,13,size=(count,8))
    second=rng.integers(0,12,size=(count,8))
    lookup=np.c_[x,np.ones(len(x))]
    vals=np.take_along_axis(lookup,src[cls],1)
    other=np.take_along_axis(lookup,second[cls],1)
    mixed=rng.random((count,8))<rng.uniform(0,.7)
    vals=np.where(mixed[cls],np.maximum(vals,other),vals)
    vals*=np.where(rng.random((count,8))<.2,-1.,1.)[cls]
    return x[:,rng.permutation(12)],vals

def init():
    global agent
    torch.set_num_threads(1)
    agent=Extractor()
def produce(job):
    seed,n=job
    x,y=map(np.stack,zip(*(example(seed+i,n)for i in range(8))))
    f,_=agent.build(x[:,:n],y[:,:n],x[:,n:])
    out=[]
    for a,b,v in zip(x,y,f.numpy()):
        memory=fit(a[:n],b[:n])
        out.append(context(v,*predict(memory,a[n:]),n))
    return np.stack(out),y[:,n:].astype("float32")

def design():
    hashes={n:sha(HOME/"discovery"/(n+".py"))for n in ["transition_train","transition_memory","recurrent_practice","recurrent_map"]}
    path=D/"design.json"
    if not path.exists():
        seal(path,dict(seed=secrets.randbits(50),files=hashes,criterion="Lower hidden log loss and at least as many complete states as incumbent and frozen on unseen validation worlds. Four rounds."))
    p=read(path)
    require(p["files"]==hashes,"changed")
    return p
def metric(logit,truth):
    return dict(loss=float(F.softplus(-logit*truth).mean()),exact=int(((logit*truth)>0).all(-1).sum()),n=int(truth.shape[0]*truth.shape[1]))
def save_net(model,j):
    buf=io.BytesIO()
    torch.save(model.state_dict(),buf)
    path=P/f"round-{j}.pt"
    require(not path.exists()or path.read_bytes()==buf.getvalue(),"overwriting")
    if not path.exists():atomic(path,buf.getvalue())
    return sha(path)
def restore(j=4):
    path=P/f"round-{j}.pt"
    require(sha(path)==read(D/f"round-{j}.json")["sha"],"changed")
    model=Trust()
    model.load_state_dict(torch.load(path,weights_only=True,map_location="cpu"))
    return model.eval()
def train():
    spec=design()
    start=time.perf_counter()
    torch.set_num_threads(2)
    torch.manual_seed(785)
    current=Trust()
    seen=[]
    enabled=False
    with ProcessPoolExecutor(5,initializer=init)as pool:
        for j in range(1,5):
            jobs=[(spec["seed"]+j*1000+i*8,128 if i%4==0 else 32)for i in range(64)]
            packets=list(pool.map(produce,jobs))
            f,z=[torch.tensor(np.concatenate(v))for v in zip(*packets)]
            seen.append((f[:384],z[:384]))
            student=copy.deepcopy(current)
            opt=torch.optim.AdamW(student.parameters(),lr=.009)
            x,y=[torch.cat(s)for s in zip(*seen)]
            for _ in range(160):
                idx=torch.randint(0,len(x),(32,))
                loss=F.softplus(-student(x[idx])*y[idx]).mean()
                opt.zero_grad()
                loss.backward()
                opt.step()
            with torch.no_grad():
                a,b=f[384:],z[384:]
                old=metric(a[...,0],b)
                before=metric(current(a),b)if enabled else old
                after=metric(student(a),b)
                accepted=after["loss"]<min(old["loss"],before["loss"])and after["exact"]>=max(old["exact"],before["exact"])
            if accepted:current=student;enabled=True
            record=dict(enabled=enabled,frozen=old,before=before,after=after,accepted=accepted,sha=save_net(current,j))
            seal(D/f"round-{j}.json",record)
            print(j,record,flush=True)
    seal(D/"training.json",dict(seconds=time.perf_counter()-start,train=1536,gate=512,pin=sha(D/"design.json")))
if __name__=="__main__":train()
