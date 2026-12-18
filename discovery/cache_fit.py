"""A second architecture. Same task distribution; six query labels per episode."""
from .concept_fit import *
from .concept_cache import CachedWorld
def fit_cache():
    torch.set_num_threads(3)
    torch.manual_seed(132327)
    m=CachedWorld()
    gen=torch.Generator().manual_seed(798215)
    devgen=torch.Generator().manual_seed(3918)
    dev=[sample(384,n+1,12,devgen)for n in (8,16,32,64)]
    optimizer=torch.optim.AdamW(m.parameters(),lr=.002,weight_decay=.005)
    shape=random.Random(14199)
    t=time.perf_counter()
    logs=[]
    total=0
    for i in range(6001):
        if i in (0,100,500,1500,3000,6000):
            with torch.no_grad():
                accuracy=[float((m(x[:,:-1],y[:,:-1],x[:,-1:])[:,0]*y[:,-1]>0).float().mean())for x,y in dev]
            buf=io.BytesIO()
            torch.save(m.state_dict(),buf)
            f=WEIGHTS/f"fast-{i}.pt"
            require(not f.exists(),"preserve checkpoint")
            atomic(f,buf.getvalue())
            logs.append(dict(i=i,elapsed=time.perf_counter()-t,accuracy=accuracy,checkpoint=sha(f),
                             tasks=i*96,evidence=total,labels=i*96*6))
            seal(DEST/f"fast-{i}.json",logs[-1])
            print(i,accuracy,logs[-1]["elapsed"],flush=True)
        if i==6000:break
        n=shape.choice([6,8,12,16,24,32,48,64])
        d=shape.choice([8,10,12,12,16])
        x,y=sample(96,n+6,d,gen)
        total+=96*n
        loss=F.softplus(-m(x[:,:n],y[:,:n],x[:,n:])*y[:,n:]).mean()
        optimizer.param_groups[0]["lr"]=.00015+.002*(.5+.5*math.cos(math.pi*i/6000))
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        nn.utils.clip_grad_norm_(m.parameters(),1.)
        optimizer.step()
    seal(DEST/"fast.json",dict(log=logs,parameters=sum(p.numel()for p in m.parameters()),
         files={s:sha(HOME/"discovery"/s)for s in ["concept_cache.py","concept_net.py","cache_fit.py"]}))
def restore(i=6000):
    m=CachedWorld()
    f=WEIGHTS/f"fast-{i}.pt"
    require(sha(f)==read(DEST/f"fast-{i}.json")["checkpoint"],"changed checkpoint")
    m.load_state_dict(torch.load(f,map_location="cpu",weights_only=True))
    return m.eval()
if __name__=="__main__":fit_cache()
