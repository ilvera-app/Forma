"""Rank a set by contrasts in predicted goals and evidence. No owner imports."""
from discovery.inductive_revision import PartialMind,torch,np
from discovery.process_mix import sample,KINDS
from forma.paths import *
from concurrent.futures import ProcessPoolExecutor
import secrets
P=STATE/"contrast-v1"
D=HOME/"results/contrast-v1"
def init():
    global agent
    torch.set_num_threads(1)
    agent=PartialMind()
def centered(x):
    return x-x.mean(1,keepdims=True)
def bank(x,z,r,q):
    replies=agent.batch(x,z,r,q)
    s=np.stack([m[0]["decision"][2]for m in replies])
    pred=np.stack([m[0]["decision"][1]for m in replies])
    flags=np.array([m[1]for m in replies])
    valid=(r>0).all(-1)
    # Contrasts in input and predicted-outcome space.
    cols=[s,np.log(np.maximum(s,1e-6)),np.log(np.maximum(1.-s,1e-6))]
    for a,b in [(q,x),(pred,z)]:
        sim=(a@b.transpose(0,2,1))/a.shape[-1]
        cols.extend([sim.max(2),sim.mean(2),sim.std(2)])
        for k in (1,4,10):
            w=np.exp((sim-1)*k)
            w/=w.sum(-1,keepdims=True)
            cols.append((w*valid[:,None]).sum(2))
            cols.extend(((w@r)[:,:,i]for i in [0,1]))
    base=np.stack(cols,-1)
    context=np.c_[flags,s.std(1),s.max(1),valid.mean(1)]
    diff=centered(base)
    features=np.concatenate([diff,centered(base*s[:,:,None]),(diff[:,:,:,None]*context[:,None,None,:]).reshape(len(s),8,-1)],2)
    return s,pred,features
def practice(jobs):
    x,z,r,q,_,y=map(np.stack,zip(*(sample(t)for t in jobs)))
    s,_,d=bank(x,z,r,q)
    return s,d,(y>0).all(-1).astype(float)
def train():
    path=D/"design.json"
    if not path.exists():
        seal(path,dict(model=sha(__file__),jobs=[(k,secrets.randbits(51))for _ in range(72)for k in [*KINDS,"temporal"]]))
    design=read(path)
    require(design["model"]==sha(__file__),"version")
    with ProcessPoolExecutor(4,initializer=init)as pool:
        samples=list(pool.map(practice,[design["jobs"][i:i+11]for i in range(0,len(design["jobs"]),11)]))
    s,x,y=map(np.concatenate,zip(*samples))
    cut=11*52
    a=x[:cut].reshape(-1,x.shape[-1])
    residual=centered(y-s)
    w=np.linalg.solve(a.T@a+18*np.eye(a.shape[1]),a.T@residual[:cut].flatten())
    def evaluate(alpha):
        p=(s+alpha*(x@w))[cut:]
        return dict(hits=int(y[cut:][np.arange(len(p)),p.argmax(1)].sum()),error=float(np.square(centered(y[cut:]-p)).mean()))
    scores=[dict(alpha=c,**evaluate(c))for c in [0.,.125,.25,.5,1.]]
    chosen=max([r for r in scores if r["error"]<=scores[0]["error"]],key=lambda t:(t["hits"],-t["error"]))
    seal(D/"fit.json",dict(w=w.tolist(),scores=scores,alpha=chosen["alpha"],protocol=key(design)))
    print(scores,chosen)
if __name__=="__main__":train()
