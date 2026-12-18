"""Audit redundancy and observation coverage on disjoint test instances."""
from evaluation.metric_check import models,ARMS,D,P
from forma.paths import *
import secrets,sys,torch

R=D/"metric/audit"
G=P/"metric/audit"
GROUPS=("crossed","orthogonal","independent","missing")
def plan():
    f=R/"protocol.json"
    files=[sha(q)for q in (__file__,HOME/"evaluation/metric_check.py",HOME/"discovery/relation_kernel.py",
                         *[D/arm/"log.json"for arm in ARMS])]
    if not f.exists():
        seal(f,dict(files=files,n=256,groups=GROUPS,orders=[3,4],seed=(1<<49)+secrets.randbits(38),
         goal="Check whether high-order results require repeated nuisance columns or having observed every relevant assignment. Include a plain dot-product attention control. Require >1 point above chance and control, with interval excluding chance, on independent and missing to claim extrapolation."))
    s=read(f)
    require(files==s["files"],"version drift")
    return s

def stream(s):
    def bits(ids,d):
        return ((ids[...,None]>>torch.arange(d))&1)*2.-1
    for g,name in enumerate(s["groups"]):
        for k in s["orders"]:
            for off in range(0,s["n"],16):
                b=16
                rng=torch.Generator().manual_seed(s["seed"]+off+g*51733+k*771901)
                rand=lambda *size:torch.rand(*size,generator=rng)
                d=12-k
                m=1<<k
                if name in ("crossed","orthogonal"):
                    # Full support of the relevant variables crossed with a nuisance table.
                    r=32//m if name=="crossed"else 16
                    core=bits(torch.arange(m),k).repeat(r,1).expand(b,-1,-1)
                    if name=="crossed":
                        ids=rand(b,1<<d).argsort(1)[:,:r]
                        irr=bits(ids,d)
                    else:
                        # Nonconstant columns of a signed Walsh matrix. No repeated,
                        # inverted, imbalanced or pairwise correlated columns.
                        code=rand(b,15).argsort(1)[:,:d]+1
                        irr=(bits(torch.arange(16),4).gt(0).float()@bits(code,4).gt(0).float().mT)%2*2-1
                        irr=irr*torch.where(rand(b,1,d)>.5,1.,-1.)
                        ids=(irr>0).long()@(1<<torch.arange(d))
                    x=torch.cat([core,irr.repeat_interleave(m,1)],-1)
                    pop=rand(b,1<<d)
                    pop.scatter_(1,ids,2.)
                    q=torch.cat([torch.where(rand(b,8,k)>.5,1.,-1.),bits(pop.argsort(1)[:,:8],d)],2)
                    if name=="orthogonal":
                        require(not x.sum(1).any() and torch.equal(x.mT@x,torch.eye(12).expand(b,-1,-1)*x.size(1)),"redundancy")
                elif name=="independent":
                    u=bits(rand(b,4096).argsort(1)[:,:40],12)
                    x,q=u[:,:32],u[:,32:]
                else:
                    # Hold out two complete relevant patterns. Inputs with either
                    # pattern never occur in these 32 observations.
                    hide=rand(b,m).argsort(1)[:,:2]
                    off_limits=((torch.arange(4096)%m)==hide[:,:,None]).any(1)
                    sample=rand(b,4096)
                    x=bits(sample.masked_fill(off_limits,2.).argsort(1)[:,:32],12)
                    q=bits(sample.masked_fill(~off_limits,2.).argsort(1)[:,:8],12)
                    require(not (x[:,:,None,:k]==q[:,None,:,:k]).all(-1).any(),"seen combination")
                require(not (x[:,:,None]==q[:,None]).all(-1).any(),"seen input")
                z=x[:,:,:k].prod(2,keepdim=True)
                y=q[:,:,:k].prod(2,keepdim=True)
                ids=rand(b,12).argsort(1)[:,None]
                x,q=[a.gather(2,ids.expand_as(a))for a in (x,q)]
                order=rand(b,x.size(1)).argsort(1)[:,:,None]
                x,z=[a.gather(1,order.expand_as(a))for a in (x,z)]
                yield name+str(k),torch.cat([x,x]),torch.cat([z,-z]),torch.cat([q,q]),torch.cat([y,-y])

@torch.inference_mode()
def run(s):
    torch.set_num_threads(2)
    nets=models()
    answers={}
    for name,x,z,q,_ in stream(s):
        values={k:m(x,z,q)for k,m in nets.items()}
        values["fixed"]=(q@x.mT).softmax(-1)@z
        for k,v in values.items():
            answers.setdefault(name,{}).setdefault(k,[]).extend((v>0).squeeze(-1).tolist())
    seal(R/"lock.json",dict(version=key(s),answers=seal(G/"answers.json",answers)))

def grade(s):
    require(read(R/"lock.json")==dict(version=key(s),answers=sha(G/"answers.json")),"lock")
    scores={}
    truth={}
    for name,x,z,q,y in stream(s):truth.setdefault(name,[]).append(y[:,:,0]>0)
    for name,arms in read(G/"answers.json").items():
        y=torch.cat(truth[name])
        scores[name]={}
        for k,v in arms.items():
            hit=torch.tensor(v)==y
            diff=hit.reshape(-1,2,16,8).float().mean((1,3)).flatten()
            rng=torch.Generator().manual_seed(483)
            boot=diff[torch.randint(len(diff),(4000,len(diff)),generator=rng)].mean(1)
            scores[name][k]=dict(n=hit.numel(),exact=int(hit.sum()),rate=float(diff.mean()),
                                 ci=torch.quantile(boot,torch.tensor([.025,.975])).tolist())
        print(name,{k:round(o["rate"],4)for k,o in scores[name].items()})
    seal(R/"scores.json",scores)
if __name__=="__main__":
    s=plan()
    if sys.argv[1]=="run":run(s)
    grade(s)
