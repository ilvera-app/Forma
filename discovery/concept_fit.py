"""Meta-train on independent ephemeral observation tables, with a no-message ablation."""
from .concept_net import *
from forma.paths import *
import sys,time,random,io
DEST=HOME/"results/neural_core"
WEIGHTS=STATE/"neural_core"
STEPS=6000
BATCH=192
def sources():
    return {f:sha(HOME/"discovery"/(f+".py")) for f in ["concept_fit","concept_net"]}
def fit(depth):
    torch.set_num_threads(2)
    torch.manual_seed(51231)
    rng=torch.Generator().manual_seed(798215)
    shape=random.Random(14199)
    val=torch.Generator().manual_seed(3918)
    dev=[sample(384,n+1,12,val)for n in (8,16,32,64)]
    m=World(depth=depth)
    optimizer=torch.optim.AdamW(m.parameters(),lr=.002,weight_decay=.005)
    log=[]
    total=0.
    num=0
    start=time.perf_counter()
    for i in range(STEPS+1):
        if i in (0,100,500,1500,3000,6000):
            with torch.no_grad():
                accuracy=[]
                for x,y in dev:
                    p=m(x[:,:-1],y[:,:-1],x[:,-1:])[:,0]
                    accuracy.append(float((p*y[:,-1]>0).float().mean()))
            buf=io.BytesIO()
            torch.save(m.state_dict(),buf)
            f=WEIGHTS/f"d{depth}-{i}.pt"
            if f.exists():raise ValueError("use a new training folder")
            atomic(f,buf.getvalue())
            log.append(dict(step=i,episodes=BATCH*i,observations=num,accuracy=accuracy,checkpoint=sha(f),
                            elapsed=time.perf_counter()-start,loss=total/max(i,1)))
            seal(DEST/f"d{depth}-{i}.json",log[-1])
            print(depth,i,accuracy,log[-1]["elapsed"],flush=True)
        if i==STEPS:break
        n=shape.choice([6,8,12,16,24,32,48,64])
        d=shape.choice([8,10,12,12,16])
        x,y=sample(BATCH,n+1,d,rng)
        num+=n*BATCH
        pred=m(x[:,:n],y[:,:n],x[:,n:])
        loss=F.softplus(-pred*y[:,n:]).mean()
        optimizer.param_groups[0]["lr"]=.00015+.002*(.5+.5*math.cos(math.pi*i/STEPS))
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        nn.utils.clip_grad_norm_(m.parameters(),1.)
        optimizer.step()
        total+=loss.item()
    seal(DEST/f"train{depth}.json",dict(log=log,parameters=sum(p.numel()for p in m.parameters()),source=sources(),
          version=torch.__version__,depth=depth,batch=BATCH))
def load_model(depth=3,step=STEPS):
    f=WEIGHTS/f"d{depth}-{step}.pt"
    require(sha(f)==read(DEST/f"d{depth}-{step}.json")["checkpoint"],"changed weights")
    m=World(depth=depth)
    m.load_state_dict(torch.load(f,map_location="cpu",weights_only=True))
    return m.eval()
if __name__=="__main__":fit(int(sys.argv[1]))
