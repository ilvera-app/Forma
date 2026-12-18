"""Fixed decision interface. No test cases or test outcomes imported."""
from discovery.process_mix import Composite,sample,KINDS,torch,np
from discovery.joint_core import Core,features,P,D,key,read,seal,require
from forma.paths import sha,HOME
from concurrent.futures import ProcessPoolExecutor
import secrets

def start():
    global agent
    torch.set_num_threads(1)
    agent=Composite()

@torch.no_grad()
def proposals(x,z,r,q):
    arms=agent.compare(x,z,r,q)
    base,density=agent.old
    previous=base.sigmoid().numpy()
    other,alternative=arms["standalone"]
    # Estimate support via independent similarity-weighted votes of actual observations.
    sim=((q[:,:,None,:]==x[:,None,:,:]).mean(-1))
    w=np.exp(10*(sim-1))
    target=(r>0).all(-1)
    neighbor=(w*target[:,None,:]).sum(-1)/w.sum(-1)
    p=density.softmax(-1)
    confidence=p.amax(2).numpy()
    agreement=(p*alternative).sum(2).numpy()
    y=features(previous,other.numpy(),confidence,neighbor,sim.max(2),1-agreement)
    return y,base.numpy(),density.argmax(-1).numpy()

def packet(items):
    x,z,r,q,_,judgment=map(np.stack,zip(*(sample(t)for t in items)))
    vec,_,_=proposals(x,z,r,q)
    return vec,(judgment>0).all(-1).astype(float)

def fit():
    path=D/"practice.json"
    files={k:sha(HOME/f"discovery/{k}.py")for k in ["joint_core","joint_choice","process_mix","inductive_revision"]}
    if not path.exists():
        seal(path,dict(files=files,rounds=[[[k,secrets.randbits(51)]for k in [*KINDS,"temporal"]for _ in range(32)]for j in range(4)]))
    p=read(path)
    require(p["files"]==files,"different inputs")
    core=Core()
    parent=key(p)
    log=[]
    with ProcessPoolExecutor(4,initializer=start)as pool:
        for i,jobs in enumerate(p["rounds"]):
            if i:core=Core(read(P/f"model{i}.json")["state"])
            batch=list(pool.map(packet,[jobs[t:t+11]for t in range(0,len(jobs),11)]))
            x,y=[np.concatenate(v)for v in zip(*batch)]
            hold=np.arange(len(x))%4==0
            student=Core(core.export())
            student.observe(x[~hold].reshape(-1,19),y[~hold].ravel())
            def check(c):
                v=c.predict(x[hold])[0]
                return dict(mse=float(np.mean((v-y[hold])**2)),hits=int(y[hold][np.arange(len(v)),v.argmax(1)].sum()))
            old,new=check(core),check(student)
            keep=new["mse"]<old["mse"] and new["hits"]>=old["hits"]
            if keep:core=student
            parent=core.checkpoint(P/f"model{i+1}.json",parent)
            log.append(dict(old=old,new=new,keep=keep,hash=parent))
            print(i,log[-1],flush=True)
    seal(D/"training.json",dict(log=log,practice=key(p)))
if __name__=="__main__":fit()
