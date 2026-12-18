"""Fixed representational challenge. Models never receive family labels or future outputs."""
from evaluation.basis_stream import load as prior_load, D, P, STEPS, MARKS, torch
from discovery.general_memory import learned
from discovery.adaptive_basis import AdaptiveBasis
from forma.paths import *
import secrets,sys,time
import torch.nn.functional as F

R=D/"adaptive-transfer"
G=P/"adaptive-transfer"
GROUPS=("path","composite","relay","shuffle")
ARMS=("adaptive","grow","fixed","parallel","single")
def load(arm,step=STEPS):
    if arm!="adaptive":return prior_load(arm,step)
    f=P/arm/f"{step}.pt"
    require(sha(f)==read(D/arm/f"{step}.json")["sha"],"adaptive version")
    return AdaptiveBasis.load(f)
def plan():
    files=[sha(q)for q in (__file__,HOME/"discovery/online_basis.py",HOME/"discovery/adaptive_basis.py",HOME/"discovery/growing_basis.py",
                           HOME/"evaluation/basis_stream.py",*[D/arm/"log.json"for arm in ARMS])]
    path=R/"protocol.json"
    if not path.exists():
        seal(path,dict(seed=secrets.randbits(51)+(1<<60),n=320,files=files,
            goal="Jointly trained growth vs frozen growth and fixed final depth, parallel raw-only and single, on pooled whole-output accuracy. More than one point vs every control for a growth advantage. Report losses vs earlier checkpoints."))
    s=read(path)
    require(s["files"]==files,"versions")
    return s

def sample(kind,seed,n=32,k=8):
    # Different widths and laws from practice. Never provide intermediate states.
    rng=torch.Generator().manual_seed(seed)
    d,c=13,7
    rand=lambda *s:torch.rand(*s,generator=rng)
    idx=lambda a,*s:torch.randint(a,s,generator=rng)
    signs=lambda *s:idx(2,*s)*2.-1
    x=signs(32,n+k,d)
    def take(u,indices):return u.gather(2,indices[:,None].expand(-1,n+k,-1))
    u=take(x,rand(32,d).argsort(1))
    if kind=="path":
        # Coupled paths with random depths, repeated inputs and a latent direction.
        z=u[:,:,:c].clone()
        for j in range(1,c):
            earlier=take(z,idx(j,32,1))[:,:,0]
            z[:,:,j]=torch.where(u[:,:,c+j-1]>0,z[:,:,j-1]*u[:,:,j],earlier)
    elif kind=="composite":
        # Random truth tables acting on overlapping triples.
        z=u[:,:,:c]
        for j in range(2):
            data=torch.cat([z,u],-1)
            ids=idx(data.size(2),32,c*3)
            key=take(data,ids).reshape(32,n+k,c,3).gt(0).long()@torch.tensor([1,2,4])
            tables=signs(32,c,8)
            z=tables[torch.arange(32)[:,None,None],torch.arange(c),key]
    elif kind=="relay":
        z=signs(32,1,c).expand(-1,n+k,-1)
        links=rand(32,c).argsort(1)
        for t in range(0,d-1,2):
            update=take(z,links)
            z=torch.cat([u[:,:,t:t+1],torch.where(u[:,:,t+1:t+2]>0,update,z)[:,:,:-1]],2)
    elif kind=="shuffle":
        z=u[:,:,:c]
        for t in range(3):
            route=rand(32,c).argsort(1)
            trigger=u[:,:,[c+2*t]]*u[:,:,[c+2*t+1]]
            z=torch.where(trigger>0,take(z,route),z)
    else:raise KeyError(kind)
    z=take(z,rand(32,c).argsort(1))
    return x[:,:n],z[:,:n],x[:,n:],z[:,n:]

@torch.inference_mode()
def run(s):
    torch.set_num_threads(2)
    systems={str(j):load("adaptive",j).net.eval() for j in MARKS}
    for arm in ARMS[1:]:systems[arm]=load(arm).net.eval()
    old=learned()
    data={}
    def pack(v):
        return ((v>0).long()@(1<<torch.arange(7))).tolist()
    for i,kind in enumerate(GROUPS):
        answers={}
        for j in range(0,s["n"],32):
            x,z,q,_=sample(kind,s["seed"]+i*1000+j)
            pred={name:net(x,z,q) for name,net in systems.items()}
            pred["erased"]=systems[str(STEPS)](x,z,q,erase_latent=True)
            base=old.core.prior.encoder(x,z,q)
            pred["original"]=base
            pred["prior_field"]=old.field(x,z,q,base)
            for name,v in pred.items():
                answers.setdefault(name,[]).extend(pack(v))
        data[kind]=answers
        print(kind,flush=True)
    seal(R/"lock.json",dict(version=key(s),answers=seal(G/"answers.json",data)))
def grade(s):
    require(read(R/"lock.json")==dict(version=key(s),answers=sha(G/"answers.json")),"lock")
    answers=read(G/"answers.json")
    report={}
    pooled={}
    for i,kind in enumerate(GROUPS):
        y=[];keep=[]
        for j in range(0,s["n"],32):
            x,z,q,t=sample(kind,s["seed"]+i*1000+j)
            y.append((t>0).long()@(1<<torch.arange(7)))
            use=~(x[:,:,None]==q[:,None]).all(3).any(1)
            use&=~(q[:,:,None]==q[:,None]).all(3).tril(-1).any(2)
            keep.append(use)
        y,keep=torch.cat(y),torch.cat(keep)
        result={}
        for name,rows in answers[kind].items():
            hit=torch.tensor(rows)[keep]==y[keep]
            pooled.setdefault(name,[]).append(hit)
            result[name]=int(hit.sum())
        report[kind]=dict(n=int(keep.sum()),hits=result)
        print(kind,report[kind])
    last=torch.cat(pooled[str(STEPS)])
    report["all"]={}
    for k,parts in pooled.items():
        hit=torch.cat(parts)
        report["all"][k]=dict(n=len(hit),correct=int(hit.sum()),rate=float(hit.float().mean()),
          gained_by_final=int((last&~hit).sum()),lost_by_final=int((hit&~last).sum()))
    print({k:round(row["rate"],4)for k,row in report["all"].items()})
    seal(R/"scores.json",report)
if __name__=="__main__":
    s=plan()
    if sys.argv[1]=="run":run(s)
    grade(s)
