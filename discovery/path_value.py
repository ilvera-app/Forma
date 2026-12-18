"""Learn a goal-conditioned frontier value from completed practice graphs.
Only a learned forecast and a requested goal enter features at deployment."""
from .process_fit import P,D,torch,np,restore,F
from torch import nn
from forma.paths import *
from scipy.sparse.csgraph import shortest_path
from scipy.sparse import csr_matrix
import secrets,io,time

def binary(v,width=8):
    return (((np.asarray(v)[...,None]>>np.arange(width))&1)*2.-1.).astype("float32")
def codes(x):
    return (np.asarray(x)>0)@(1<<np.arange(x.shape[-1]))
S=binary(np.arange(256))

def inputs(commands):
    return np.column_stack([np.repeat(S,len(commands),axis=0),np.tile(binary(commands,4),(256,1))])

@torch.no_grad()
def compile_model(net,commands,events):
    starts,acts,ends=np.asarray(events,int).T
    obs=np.c_[S[starts],binary(np.asarray(commands)[acts],4)]
    ctx=net.observe(torch.from_numpy(obs[None]),torch.from_numpy(S[ends][None]))
    q=torch.from_numpy(inputs(commands))
    prediction=torch.cat([net(ctx,b[None])[0]for b in q.split(128)]).numpy()
    return np.tanh(prediction*.5).reshape(256,len(commands),8)

def descriptors(mu,goal):
    # Closest predicted approach to the goal over multiple horizons.
    # These recurrences operate on predictions alone.
    target=S[goal]
    arg=codes(mu)
    shape=mu.shape[:2]
    expand=lambda x:np.broadcast_to(x,shape)
    confidence=abs(mu)
    agreement=mu*target
    cols=[expand((S@target)[:,None]/8),agreement.mean(2),agreement.min(2),
          confidence.mean(2),confidence.min(2),(mu*S[:,None]).mean(2),
          np.mean((mu>0)==(target>0),axis=2),np.std(agreement,axis=2)]
    closest=(S@target)/8
    for i in range(1,17):
        future=closest[arg]
        if i in (2,4,8,16):cols.append(future)
        closest=np.maximum(closest,future.max(1))
    return np.stack(cols,-1).astype("float32")

class PathValue(nn.Module):
    def __init__(self):
        super().__init__()
        self.net=nn.Sequential(nn.Linear(12,32),nn.SiLU(),nn.Linear(32,16),nn.SiLU(),nn.Linear(16,1))
    def forward(self,x):
        return self.net(x).squeeze(-1)
    @torch.no_grad()
    def priorities(self,mu,goal):
        return self(torch.from_numpy(descriptors(mu,goal))).numpy()

def random_process(seed):
    # Independent random transformations for practice only.
    rng=np.random.default_rng(seed)
    commands=rng.choice(16,4,replace=False)
    grid=inputs(commands).reshape(256,4,12)
    mode=rng.integers(5)
    cols=[]
    for a in range(4):
        x=grid[:,a]
        p=rng.permutation(8)
        out=x[:,p].copy()
        if mode==0:
            sites=rng.choice(8,3,replace=False)
            out=x[:,:8].copy()
            out[:,sites]*=-1
        elif mode==1:
            for _ in range(3):
                i,j,k=rng.choice(8,3,replace=False)
                out[:,i]=np.where(out[:,j]>0,out[:,k],-out[:,i])
        elif mode==2:
            out[:,rng.choice(8,2,replace=False)]=x[:,8:10]
        elif mode==3:
            out=x[:,:8].copy()
            out[:,p[:3]]=x[:,p[1:4]]
            out[:,p[3]]=x[:,p[0]]*x[:,p[5]]
        else:
            out=np.where(x@rng.normal(size=(12,8))>0,1.,-1.)
        cols.append(codes(out))
    table=np.stack(cols,1)
    idx=rng.choice(table.size,32,replace=False)
    obs=np.column_stack([idx//4,idx%4,table.ravel()[idx]])
    return table,commands,obs

def packet(net,seed):
    rng=np.random.default_rng(seed+991)
    table,commands,obs=random_process(seed)
    mu=compile_model(net,commands,obs)
    # The teacher obtains every one-step edge during practice. Distances
    # are computed only here and never requested on a test environment.
    graph=csr_matrix((np.ones(table.size),(table.ravel(),np.repeat(np.arange(256),4))),shape=(256,256))
    values=[]
    for goal in rng.choice(np.unique(table),3,replace=False):
        dist=shortest_path(graph,indices=int(goal),unweighted=True,directed=True)
        choices=dist[table]
        allowed=np.flatnonzero(np.isfinite(dist)&(dist>0)&(np.ptp(np.minimum(choices,300),axis=1)>0))
        if not len(allowed):continue
        idx=rng.choice(allowed,48)
        labels=(choices[idx]<dist[idx,None]).astype("float32")
        values.append((descriptors(mu,goal)[idx],labels))
    return values

def save_model(model,j):
    stream=io.BytesIO()
    torch.save(model.state_dict(),stream)
    f=P/f"path-{j}.pt"
    require(not f.exists()or f.read_bytes()==stream.getvalue(),"archive collision")
    if not f.exists():atomic(f,stream.getvalue())
    return sha(f)

@torch.no_grad()
def evaluate(m,x,y):
    output=m(x)
    return dict(correct=int(y.gather(1,output.argmax(1,keepdim=True)).sum()),n=len(y),
        loss=float(F.binary_cross_entropy_with_logits(output,y)))

def train():
    start=time.perf_counter()
    torch.manual_seed(6352)
    torch.set_num_threads(2)
    net=restore()
    pin=D/"path-practice.json"
    if not pin.exists():seal(pin,dict(seed=secrets.randbits(46),file=sha(Path(__file__)),
        training="4 x 180 new fully traversed practice graphs, each round 40 independent validation graphs. Keep only lower loss with no decline in successful steps."))
    spec=read(pin)
    require(spec["file"]==sha(Path(__file__)),"changed")
    policy=PathValue()
    student=PathValue()
    student.load_state_dict(policy.state_dict())
    optimizer=torch.optim.AdamW(student.parameters(),lr=.004)
    bank=[]
    reports=[]
    for j in range(1,5):
        sets=[packet(net,spec["seed"]+1000*j+i)for i in range(220)]
        bank.extend(sum(sets[:180],[]))
        def unpack(data):return tuple(torch.from_numpy(np.concatenate(a))for a in zip(*data))
        x,y=unpack(bank)
        check=unpack(sum(sets[180:],[]))
        for _ in range(320):
            idx=torch.randint(len(x),(192,))
            z=student(x[idx])
            labels=y[idx]
            rank=-(z.log_softmax(1)*labels).sum(1)/labels.sum(1)
            loss=F.binary_cross_entropy_with_logits(z,labels)+rank.mean()
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
        old=evaluate(policy,*check)
        fresh=evaluate(student,*check)
        keep=fresh["loss"]<old["loss"]and fresh["correct"]>=old["correct"]
        if keep:policy.load_state_dict(student.state_dict())
        reports.append(dict(old=old,new=fresh,accepted=keep,sha=save_model(policy,j)))
        print(j,old,fresh,keep,flush=True)
    seal(D/"path-training.json",dict(pin=sha(pin),log=reports,seconds=time.perf_counter()-start))

def load_policy(j=4):
    f=P/f"path-{j}.pt"
    require(sha(f)==read(D/"path-training.json")["log"][j-1]["sha"],"changed")
    m=PathValue()
    m.load_state_dict(torch.load(f,map_location="cpu",weights_only=True))
    return m.eval()
if __name__=="__main__":train()
