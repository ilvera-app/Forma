"""Learn outcome aggregation from unlabeled random machines by executing withheld inputs."""
from forma.paths import *
from .relation_bank import features
from .concept_joint import load_joint
from .concept_policy import p
import numpy as np,torch,io,time,sys
from torch import nn
from concurrent.futures import ProcessPoolExecutor
P=STATE/"relations"
D=HOME/"results/relations"
def practice(seed):
    rng=np.random.default_rng(seed)
    x=rng.choice([-1.,1.],size=(48,12))
    h=8
    family=rng.integers(5)
    if family==0:
        # Latent switching between arbitrary coordinate permutations.
        z=x[:,:h].copy()
        for u in rng.permutation(4)[:rng.integers(1,5)]:
            j=rng.permutation(h)
            z=np.where(x[:,[h+u]]>0,z[:,j],z)
        if rng.random()<.45:
            for _ in range(3):
                i,j=rng.choice(h,2,replace=False)
                z[:,[i,j]]=np.sort(z[:,[i,j]],axis=1)
    elif family==1:
        z=x[:,:h].copy()
        for _ in range(rng.integers(4,17)):
            i,j,k=rng.choice(h,3,replace=False)
            z[:,i]=np.where(z[:,j]>0,z[:,k],z[:,i])
    elif family==2:
        # Diverse random truth tables.
        columns=[]
        for _ in range(h):
            k=rng.integers(1,6)
            a=rng.choice(x.shape[1],k,replace=False)
            columns.append(rng.choice([-1.,1.],2**k)[(x[:,a]>0)@(1<<np.arange(k))])
        z=np.stack(columns,1)
    elif family==3:
        w=rng.normal(size=(12,h))*(rng.random((12,h))<rng.uniform(.1,.8))
        z=np.where(x@w+rng.normal(size=(1,h))*.4>0,1.,-1.)
    else:
        z=x[:,:h].copy()
        for _ in range(10):
            i,j,k=rng.choice(h,3,replace=False)
            z[:,i]=rng.choice([1,-1])*z[:,j]*z[:,k]
    return x[:,rng.permutation(12)],z[:,rng.permutation(h)]

def init():
    global M
    torch.set_num_threads(1)
    M=load_joint()
@torch.inference_mode()
def collect(start):
    x,z=map(np.stack,zip(*(practice(708917+i)for i in range(start,start+16))))
    y=p(M,x[:,:32],z[:,:32],x[:,32:])*2-1
    f=np.stack([features(a[:32],b[:32],a[32:],c)for a,b,c in zip(x,z,y)])
    return f.astype("float32"),z[:,32:].astype("float32")
class Refine(nn.Module):
    def __init__(self):
        super().__init__()
        self.score=nn.Sequential(nn.Linear(15,32),nn.SiLU(),nn.Linear(32,32),nn.SiLU(),nn.Linear(32,1))
        self.mix=nn.Sequential(nn.Linear(15,32),nn.SiLU(),nn.Linear(32,5))
    def forward(self,f):
        v=f[...,:5].clamp(-.997,.997)
        base=2*torch.atanh(v)
        return (base*self.mix(f).softmax(-1)).sum(-1)+self.score(f).squeeze(-1)
def train():
    start=time.perf_counter()
    torch.set_num_threads(2)
    torch.manual_seed(9197)
    with ProcessPoolExecutor(5,initializer=init)as pool:
        chunks=list(pool.map(collect,range(0,4096,16)))
    x,y=[torch.from_numpy(np.concatenate(a))for a in zip(*chunks)]
    student=Refine()
    opt=torch.optim.AdamW(student.parameters(),lr=.004)
    record=[]
    for i in range(17):
        if i in (0,1,4,8,16):
            with torch.no_grad():
                logits=student(x[-256:])
                truth=y[-256:]
                loss=float(torch.nn.functional.softplus(-logits*truth).mean())
                acc=float((logits*truth>0).float().mean())
                base=float((x[-256:,...,0]*truth>0).float().mean())
                record.append(dict(epoch=i,accuracy=acc,loss=loss,base=base))
                print(record[-1],flush=True)
                b=io.BytesIO()
                torch.save(student.state_dict(),b)
                path=P/f"stage-{i}.pt"
                require(not path.exists(),"already trained")
                atomic(path,b.getvalue())
                record[-1]["sha"]=sha(path)
        if i==16:break
        for ids in torch.randperm(len(x)-256).split(64):
            opt.zero_grad()
            loss=torch.nn.functional.softplus(-student(x[ids])*y[ids]).mean()
            loss.backward()
            opt.step()
    seal(D/"training.json",dict(train=3840,validation=256,log=record,seconds=time.perf_counter()-start,
        base=sha(STATE/"neural_core/joint-2200.pt"),source={n:sha(HOME/"discovery"/(n+".py"))for n in ["relation_learn","relation_bank"]}))
if __name__=="__main__":train()
