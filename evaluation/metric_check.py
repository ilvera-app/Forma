"""Compare the final models on all three challenges with independent seeds."""
from discovery.relation_kernel import MetricStream
from discovery.adaptive_basis import AdaptiveBasis
from discovery.raw_graph import GraphStream
from discovery.autonomous_learning import Learner
from evaluation.basis_blindspot import panel,D,P
from evaluation.graph_check import batches
from forma.paths import *
import secrets,sys,torch

R=D/"metric/check"
G=P/"metric/check"
ARMS=["autonomous","graph","metric","varied","varied-basis"]

def plan():
    f=R/"protocol.json"
    files=[sha(q)for q in (__file__,HOME/"discovery/relation_kernel.py",HOME/"evaluation/basis_blindspot.py",
          HOME/"evaluation/graph_check.py",HOME/"evaluation/lifetime_check.py",
          HOME/"evaluation/adaptive_basis_transfer.py",*[D/arm/"log.json"for arm in ARMS])]
    if not f.exists():
        seal(f,dict(files=files,n=512,groups=4,size=192,orders=[2,3,4],seed=(1<<47)+secrets.randbits(38),
           goal="Measure all arms on disjoint high-order probes, new worlds and shifted mechanisms. No changes after the test. Report per-question exactness. Compare with the same sensor data in both architectures."))
    s=read(f)
    require(files==s["files"],"version drift")
    return s

def stream(s):
    for name,x,z,q,y in panel(s):
        yield name,x,z,q,y,torch.ones_like(y[:,:,0],dtype=torch.bool)
    for name,group,x,z,q,y,mask in batches(s):
        yield name,x,z,q,y,mask

def models():
    output={}
    for arm in ARMS:
        f=P/arm/"stage-7.pt"
        require(sha(f)==read(D/arm/"log.json")[-1]["snapshot" if arm=="autonomous"else "sha"],"training")
        if arm=="autonomous":output[arm]=Learner(f).teacher
        elif arm=="graph":output[arm]=GraphStream.load(f).net.eval()
        elif arm=="varied-basis":output[arm]=AdaptiveBasis.load(f).net.eval()
        else:output[arm]=MetricStream.load(f).net.eval()
    a=MetricStream.load(P/"varied/stage-7.pt")
    b=AdaptiveBasis.load(P/"varied-basis/stage-7.pt")
    require(torch.equal(a.rng.get_state(),b.rng.get_state()) and a.worlds==b.worlds,"exposure")
    require(all(torch.equal(x,y)for t,u in zip(a.replay,b.replay,strict=True)for x,y in zip(t,u,strict=True)),"replay")
    return output

def pack(value):
    return (value>0).long()@(1<<torch.arange(value.size(2)))

@torch.inference_mode()
def run(s):
    torch.set_num_threads(2)
    nets=models()
    answers={}
    for name,x,z,q,_,mask in stream(s):
        for k,m in nets.items():
            value=m(x,z,q)
            answers.setdefault(name,{}).setdefault(k,[]).extend(pack(value).tolist())
    seal(R/"lock.json",dict(version=key(s),answers=seal(G/"answers.json",answers)))

def grade(s):
    require(read(R/"lock.json")==dict(version=key(s),answers=sha(G/"answers.json")),"lock")
    scores={}
    truth={}
    for name,x,z,q,y,mask in stream(s):truth.setdefault(name,[]).append((pack(y),mask))
    for name,arms in read(G/"answers.json").items():
        y,ok=map(torch.cat,zip(*truth[name]))
        scores[name]={}
        for k,v in arms.items():
            hit=(torch.tensor(v)==y)&ok
            stats=dict(n=int(ok.sum()),exact=int(hit.sum()),rate=float(hit.sum()/ok.sum()))
            if name.isnumeric():
                a=hit.reshape(-1,2,16,8)
                stats["both"]=int(a.all(1).sum())
                diff=a.float().mean((1,3)).flatten()
                rng=torch.Generator().manual_seed(483)
                boot=diff[torch.randint(len(diff),(4000,len(diff)),generator=rng)].mean(1)
                stats["ci"]=torch.quantile(boot,torch.tensor([.025,.975])).tolist()
            scores[name][k]=stats
        print(name,{k:round(o["rate"],4)for k,o in scores[name].items()})
    seal(R/"scores.json",scores)
if __name__=="__main__":
    s=plan()
    if sys.argv[1]=="run":run(s)
    grade(s)
