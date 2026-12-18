"""Fresh environments, identical measured data, no model selection."""
from evaluation.lifetime_check import stream
from evaluation.lifetime_stream import D,P
from discovery.learning_engine import LearningEngine
from discovery.adaptive_basis import AdaptiveBasis
from forma.paths import *
import torch,secrets,sys
R=D/"comparison"
G=P/"comparison"
ARMS=("single","separate","static")

def plan():
    f=R/"protocol.json"
    files=[sha(q)for q in (__file__,HOME/"evaluation/lifetime_control.py",HOME/"evaluation/lifetime_check.py",
             D/"log.json",*[D/arm/"last.json"for arm in ARMS])]
    if not f.exists():
        seal(f,dict(files=files,groups=4,size=384,seed=(1<<41)+secrets.randbits(38),
           goal="Final deployed vs equally trained fixed and separate, earlier field and zeroing the learned coordinates. More than one point vs both capacity controls for a growth advantage."))
    s=read(f)
    require(s["files"]==files,"versions")
    return s

@torch.inference_mode()
def run(s):
    torch.set_num_threads(2)
    models={}
    for arm in ARMS:
        f=P/arm/"last.pt"
        require(sha(f)==read(D/arm/"last.json")["sha"],"control")
        models[arm]=AdaptiveBasis.load(f).net.eval()
    log=read(D/"log.json")
    for j in (0,7):
        f=P/f"stage-{j}.pt"
        require(sha(f)==log[j]["snapshot"],"training")
        m=LearningEngine(f)
        models["early" if j==0 else "final"]=m.teacher
    out={}
    for group,data,_ in stream(s):
        x,z,r,q=data
        scores={name:model(x,z,q)for name,model in models.items()}
        scores["erased"]=m.teacher(x,z,q,erase_latent=True)
        a,b,h=m.policy.base.model.infer(x,z,q)
        trust=m.policy.base.model.trust(h)
        scores["prior"]=torch.where((trust[:,:,1]>trust[:,:,0])[:,:,None],b,a)
        for k,v in scores.items():
            out.setdefault(k,[]).extend(((v>0).long()@(1<<torch.arange(8))).tolist())
    seal(R/"lock.json",dict(version=key(s),answers=seal(G/"answers.json",out)))

def grade(s):
    require(read(R/"lock.json")==dict(version=key(s),answers=sha(G/"answers.json")),"lock")
    labels=torch.cat([truth[0]for g,part,truth in stream(s)])
    actual=(labels>0).long()@(1<<torch.arange(8))
    hit={k:torch.tensor(t)==actual for k,t in read(G/"answers.json").items()}
    report={}
    for k,v in hit.items():
        diff=(hit["final"].float()-v.float()).mean(1)
        rng=torch.Generator().manual_seed(483)
        boot=diff[torch.randint(len(diff),(4000,len(diff)),generator=rng)].mean(1)
        report[k]=dict(correct=int(v.sum()),n=v.numel(),exact=float(v.float().mean()),
                 families=v.reshape(s["groups"],-1).sum(1).tolist(),gained=int((~v&hit["final"]).sum()),
                 lost=int((v&~hit["final"]).sum()),ci=torch.quantile(boot,torch.tensor([.025,.975])).tolist())
    print({k:round(v["exact"],4)for k,v in report.items()})
    seal(R/"scores.json",report)
if __name__=="__main__":
    s=plan()
    if sys.argv[1]=="run":run(s)
    grade(s)
