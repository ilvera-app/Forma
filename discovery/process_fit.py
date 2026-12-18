"""Independent practice episodes. Validation worlds are replaced after every round."""
from .process_core import Process,torch,np
from forma.paths import *
import time,copy,io,secrets,sys
import torch.nn.functional as F

P=STATE/"process-v1"
D=HOME/"results/process-v1"
B=16
K=5
ROUNDS=4
UPDATES=400

def practice(seed,b=B,k=K,horizon=8):
    rng=np.random.default_rng(seed)
    signs=lambda shape:rng.choice([-1.,1.],shape).astype(np.float32)
    rows=np.arange(b)[:,None]
    src=rng.integers(12,size=(b,16,8))
    rhs=rng.integers(12,size=(b,16,8))
    gates=rng.integers(12,size=(b,16,8))
    keys=rng.integers(0,4,(b,4))
    families=rng.integers(0,6,b)
    regimes=rng.integers(0,1<<rng.integers(0,5,(b,1)),(b,16))
    masks=rng.random((b,16,8))<rng.uniform(.1,.8,(b,1,1))
    polarity=np.where(rng.random((b,16,8))<.13,-1.,1.).astype(np.float32)
    for i,f in enumerate(families):
        if f==0:
            src[i]=rng.random((16,8)).argsort(1)
        if f in (2,3,4,5):
            src[i]=src[i,0]
            rhs[i]=rhs[i,0]
            polarity[i]=polarity[i,0]
        if f==3:gates[i]=gates[i,0]
        if f==4:src[i]=np.arange(8)
        if f==5:
            src[i]=rng.permutation(8)
            rhs[i]=rng.integers(8,12,(1,8))
    def step(v):
        cmd=(v[:,:,8:][rows[:,:,None],np.arange(v.shape[1])[None,:,None],keys[:,None,:]]>0)@(1<<np.arange(4))
        regime=regimes[rows,cmd]
        def take(w):return np.take_along_axis(v,w[rows,regime],2)
        a,c,g=take(src),take(rhs),take(gates)
        m=masks[rows,regime]
        ops=[a,np.where(m,a,c),np.where(g>0,a,c),a*c,
            np.where(m,np.maximum(a,c),a),np.where(m,c,a)]
        return np.stack(ops,axis=1)[np.arange(b),families]*polarity[rows,regime]
    ids=np.array([rng.choice(4096,32+k,replace=False)for _ in range(b)])
    x=(((ids[:,:,None]>>np.arange(12))&1)*2-1).astype(np.float32)
    support=x[:,:32]
    state=x[:,32:,:8]
    actions=signs((horizon,b,k,4))
    actions[0]=x[:,32:,8:]
    path=[state]
    for event in actions:path.append(step(np.concatenate([path[-1],event],2)))
    return tuple(torch.tensor(v,dtype=torch.float32)for v in [support,step(support),actions,np.stack(path)])

def objective(model,data,through):
    x,z,actions,path=data
    ctx=model.observe(x,z)
    state=path[0]
    losses=[]
    correct=[]
    for i,a in enumerate(actions):
        # The control sees exactly the same executed transitions and gradient
        # budget, but resets to the real preceding state while learning.
        out=model(ctx,torch.cat([state if through else path[i],a],2))
        losses.append(F.softplus(-out*path[i+1]).mean())
        correct.append(((out*path[i+1])>0).all(2).float().mean())
        state=(out/2).tanh()
    return torch.stack(losses).mean(),torch.stack(correct)

@torch.no_grad()
def score(model,packets):
    model.eval()
    values=[]
    for x,z,actions,path in packets:
        ctx=model.observe(x,z)
        state=path[0]
        losses=[]
        correct=[]
        alive=torch.ones_like(state[:,:,0],dtype=torch.bool)
        for i,a in enumerate(actions):
            out=model(ctx,torch.cat([state,a],2))
            state=torch.where(out>0,1.,-1.)
            exact=(state==path[i+1]).all(2)
            alive &= exact
            losses.append(float(F.softplus(-out*path[i+1]).mean()))
            correct.append(float(exact.float().mean()))
        values.append([np.mean(losses),correct[0],np.mean(correct),correct[-1],float(alive.float().mean())])
    return dict(zip(["loss","one","mean","last","path"],np.mean(values,axis=0).tolist()))

def snapshot(net,name):
    f=P/(name+".pt")
    buf=io.BytesIO()
    torch.save(net.state_dict(),buf)
    require(not f.exists()or f.read_bytes()==buf.getvalue(),"archive collision")
    if not f.exists():atomic(f,buf.getvalue())
    return sha(f)

def design():
    hashes={n:sha(HOME/"discovery"/(n+".py"))for n in ("process_fit","process_core")}
    f=D/"practice.json"
    if not f.exists():seal(f,dict(files=hashes,seed=secrets.randbits(47),rounds=ROUNDS,
        updates=UPDATES,batch=B,criterion="Lower full-trajectory log loss and at least as many complete states across eight steps. Controls keep all scheduled updates."))
    p=read(f)
    require(p["files"]==hashes,"changed")
    return p

def train():
    start=time.perf_counter()
    torch.set_num_threads(3)
    torch.manual_seed(7306)
    pin=design()
    init=Process()
    incumbent=copy.deepcopy(init)
    students={k:copy.deepcopy(init)for k in ["through","one"]}
    optimizer={k:torch.optim.AdamW(net.parameters(),lr=.004)for k,net in students.items()}
    for j in range(1,ROUNDS+1):
        for i in range(UPDATES):
            data=practice(pin["seed"]+j*10000+i,horizon=1+i%6)
            for k,net in students.items():
                net.train()
                opt=optimizer[k]
                opt.zero_grad()
                loss,_=objective(net,data,k=="through")
                loss.backward()
                torch.nn.utils.clip_grad_norm_(net.parameters(),2)
                opt.step()
        held=[practice(pin["seed"]+j*10000+2000+i)for i in range(24)]
        before=score(incumbent,held)
        after=score(students["through"],held)
        accept=after["loss"]<before["loss"]and after["mean"]>=before["mean"]
        if accept:incumbent=copy.deepcopy(students["through"])
        report=dict(round=j,before=before,after=after,accepted=accept,control=score(students["one"],held),
            sha={k:snapshot(net,f"{k}-{j}")for k,net in dict(**students,kept=incumbent).items()})
        seal(D/f"round-{j}.json",report)
        print(j,accept,before,after,report["control"],flush=True)
    seal(D/"training.json",dict(files=pin["files"],seconds=time.perf_counter()-start,
        episodes=B*ROUNDS*UPDATES,parameters=sum(t.numel()for t in init.parameters()),
        rounds=[sha(D/f"round-{j}.json")for j in range(1,ROUNDS+1)]))

def restore(k="kept",j=ROUNDS):
    record=read(D/f"round-{j}.json")
    f=P/f"{k}-{j}.pt"
    require(sha(f)==record["sha"][k],"changed weights")
    m=Process()
    m.load_state_dict(torch.load(f,map_location="cpu",weights_only=True))
    return m.eval()
if __name__=="__main__":train()
