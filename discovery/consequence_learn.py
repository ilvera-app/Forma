"""Independent practice with verifiable consequences. Same evidence, two learning signals."""
from .consequence import Consequences,Evidence,torch,F,np
from .relation_learn import practice
from forma.paths import *
from concurrent.futures import ProcessPoolExecutor
import time,io

P=STATE/"relations/consequence"
D=HOME/"results/relations/consequence"

def random_program(seed):
    rng=np.random.default_rng(seed)
    x,z=practice(seed)
    # Randomly superpose recurrent gates and random sparse circuits.
    if rng.random()<.54:
        z=x[:,rng.choice(x.shape[1],8,replace=False)].copy()
        for j in range(rng.integers(3,17)):
            i,a,b=rng.choice(8,3,replace=False)
            k=rng.integers(12)
            if rng.random()<.6:
                z[:,i]=np.where(x[:,k]>0,z[:,a],z[:,b])
            else:
                z[:,i]=np.where(z[:,a]>0,z[:,b],-z[:,i])
    # Random objectives are generated separately from the mechanism.
    labels=[]
    for j in range(2):
        axes=rng.choice(8,rng.integers(1,5),replace=False)
        if rng.random()<.5:
            w=rng.normal(size=len(axes))
            labels.append(np.where(z[:,axes]@w>0,1,-1))
        else:
            codes=(z[:,axes]>0)@(1<<np.arange(len(axes)))
            labels.append(rng.choice([-1,1],size=2**len(axes))[codes])
    return x,z,np.stack(labels,1)

def init():
    global agent
    torch.set_num_threads(1)
    agent=Evidence()
def packet(i):
    x,z,r=map(np.stack,zip(*(random_program(18871100+i+j)for j in range(16))))
    f=agent.build((x[:,:32],z[:,:32],r[:,:32],x[:,32:40]))
    y=z[:,32:40]
    ids=(y>0)@(1<<np.arange(7,-1,-1))
    ok=(r[:,32:40]>0).all(-1).astype("float32")
    return (*[v.numpy().astype("float16") for v in f],ids,ok)

def update(data,kind):
    torch.manual_seed(916)
    m=Consequences()
    opt=torch.optim.AdamW(m.parameters(),lr=.004)
    log=[]
    for epoch in range(9):
        if epoch in (0,1,4,8):
            with torch.no_grad():
                *xs,ids,ok=[v[-256:]for v in data]
                out,density,_=m(*xs)
                log.append(dict(epoch=epoch,effect=float((density.argmax(-1)==ids).float().mean()),
                    choice=float(ok.gather(1,out.argmax(1,keepdim=True)).mean())))
                stream=io.BytesIO()
                torch.save(m.state_dict(),stream)
                path=P/f"{kind}-{epoch}.pt"
                require(not path.exists(),"already trained")
                atomic(path,stream.getvalue())
                log[-1]["sha"]=sha(path)
                print(kind,log[-1],flush=True)
        if epoch==8:break
        for indices in torch.randperm(len(data[0])-256).split(64):
            *xs,ids,ok=[v[indices]for v in data]
            out,density,_=m(*xs)
            if kind=="imitate":
                # Frozen teacher predictions challenge the claim that confidence alone teaches.
                with torch.no_grad():
                    _,_,ref,mask,_,goals,_=xs
                    dist=(.5*ref@m.states.T+(mask-1)*50).softmax(-1)
                    ids=dist.argmax(-1)
                    ok=((dist*goals[:,None]).sum(-1)>.5).float()
            loss=F.cross_entropy(density.flatten(0,1),ids.flatten())
            if kind!="effect":
                good=ok.sum(1)
                rank=-(F.log_softmax(out,1)*ok).sum(1)/good.clamp_min(1)
                loss=loss+.6*F.binary_cross_entropy_with_logits(out,ok)+.7*rank.mean()
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(m.parameters(),2)
            opt.step()
    return log
if __name__=="__main__":
    start=time.perf_counter()
    torch.set_num_threads(3)
    with ProcessPoolExecutor(5,initializer=init)as pool:
        chunks=list(pool.map(packet,range(0,4096,16)))
    data=[torch.from_numpy(np.concatenate(a)).float()for a in zip(*chunks)]
    data[-2]=data[-2].long()
    log={k:update(data,k)for k in ["real","effect","imitate"]}
    seal(D/"training.json",dict(train=3840,validation=256,epochs=8,logs=log,seconds=time.perf_counter()-start,
        files={n:sha(HOME/"discovery"/(n+".py"))for n in ["consequence","consequence_learn","relation_model","relation_learn","relation_bank"]}))
