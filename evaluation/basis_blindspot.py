"""Frozen diagnostic. Paired worlds with the same low-order statistics and opposite answers."""
from forma.paths import *
from discovery.raw_graph import GraphStream
from discovery.basis_runtime import Learner
import secrets,sys,torch

D=HOME/"results/basis-stream"
P=STATE/"basis-stream"
R=D/"twins"
G=P/"twins"

def plan():
    f=R/"protocol.json"
    files=[sha(q)for q in (__file__,HOME/"discovery/raw_graph.py",HOME/"discovery/growing_basis.py",
             D/"graph/log.json",D/"autonomous/log.json")]
    if not f.exists():
        seal(f,dict(files=files,n=256,orders=[2,3,4],seed=(1<<45)+secrets.randbits(38),
           goal="Can learned internal variables resolve opposite rules invisible to each raw input and each input pair? Include order two as positive control. Score signed effects, a correct answer in both worlds, and confidence. Compare against layers with cross-pass state erased. No training."))
    s=read(f)
    require(files==s["files"],"version drift")
    return s

def panel(s):
    # Every relevant assignment occurs equally often with every nuisance row.
    # Questions use disjoint nuisance rows, so no complete input ever recurs.
    for order in s["orders"]:
        m=1<<order
        for offset in range(0,s["n"],16):
            g=torch.Generator().manual_seed(s["seed"]+100000*order+offset)
            b=16
            u=((torch.arange(m)[:,None]>>torch.arange(order))&1)*2.-1
            u=u.repeat(32//m,1).expand(b,-1,-1)
            v=torch.rand(b,1<<(12-order),generator=g).argsort(1)[:,:32//m+8]
            v=((v[:,:,None]>>torch.arange(12-order))&1)*2.-1
            x=torch.cat([u,v[:,:-8].repeat_interleave(m,1)],2)
            query=(torch.randint(2,(b,8,order),generator=g)*2.-1)
            q=torch.cat([query,v[:,-8:]],2)
            sign=torch.randint(2,(b,1,1),generator=g)*2.-1
            z=u.prod(2,keepdim=True)*sign
            y=query.prod(2,keepdim=True)*sign
            idx=torch.rand(b,12,generator=g).argsort(1)
            x,q=[a.gather(2,idx[:,None].expand(-1,a.size(1),-1))for a in (x,q)]
            row=torch.rand(b,32,generator=g).argsort(1)
            x,z=[a.gather(1,row[:,:,None].expand(-1,-1,a.size(2)))for a in (x,z)]
            require(not (x[:,:,None]==q[:,None]).all(-1).any(),"overlap")
            if order>2:
                require(not z.sum(1).any() and not (z.mT@x).any() and not (x.mT@(x*z)).any(),"leak")
            yield str(order),torch.cat([x,x]),torch.cat([z,-z]),torch.cat([q,q]),torch.cat([y,-y])

@torch.inference_mode()
def run(s):
    torch.set_num_threads(2)
    models={}
    for arm in ("autonomous","graph"):
        for i in (0,7):
            f=P/arm/f"stage-{i}.pt"
            require(sha(f)==read(D/arm/"log.json")[i]["snapshot" if arm=="autonomous"else "sha"],"training")
            models[arm+str(i)]=Learner(f).teacher if arm=="autonomous" else GraphStream.load(f).net.eval()
    out={}
    for tag,x,z,q,_ in panel(s):
        values={k:m(x,z,q) for k,m in models.items()}
        for name in ("autonomous7","graph7"):
            values[name+"_reset"]=models[name](x,z,q,erase_latent=True)
        for k,v in values.items():
            out.setdefault(tag,{}).setdefault(k,[]).extend(v.squeeze(-1).tolist())
    seal(R/"lock.json",dict(version=key(s),answers=seal(G/"answers.json",out)))

def grade(s):
    require(read(R/"lock.json")==dict(version=key(s),answers=sha(G/"answers.json")),"lock")
    scores={}
    for tag,arms in read(G/"answers.json").items():
        y=torch.cat([y for t,x,z,q,y in panel(s)if t==tag]).squeeze(-1)
        scores[tag]={}
        for name,v in arms.items():
            h=torch.tensor(v)
            hits=((h>0)==(y>0)).reshape(-1,2,16,8)
            diff=hits.float().mean((1,3)).flatten()
            rng=torch.Generator().manual_seed(483)
            boot=diff[torch.randint(len(diff),(4000,len(diff)),generator=rng)].mean(1)
            scores[tag][name]=dict(n=hits.numel(),exact=int(hits.sum()),both=int(hits.all(1).sum()),
                rate=float(diff.mean()),ci=torch.quantile(boot,torch.tensor([.025,.975])).tolist(),
                mean_confidence=float(h.abs().sigmoid().mean()))
        print(tag,{k:round(o["rate"],4)for k,o in scores[tag].items()})
    seal(R/"scores.json",scores)
if __name__=="__main__":
    s=plan()
    if sys.argv[1]=="run":run(s)
    grade(s)
