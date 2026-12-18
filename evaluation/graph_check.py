"""Precommit new worlds before grading learned representations on two distributions."""
from evaluation.graph_stream import D,P,GraphStream
from evaluation.autonomous_stream import D as A,P as B,LearningEngine
from evaluation.lifetime_check import stream
from evaluation.adaptive_basis_transfer import GROUPS,sample
from forma.paths import *
import secrets,sys,torch

R=D/"check"
G=P/"check"

def plan():
    f=R/"protocol.json"
    files=[sha(q) for q in (__file__,HOME/"discovery/raw_graph.py",HOME/"discovery/growing_basis.py",
          HOME/"evaluation/graph_stream.py",HOME/"evaluation/adaptive_basis_transfer.py",
          HOME/"evaluation/lifetime_check.py",D/"log.json",A/"log.json")]
    if not f.exists():
        seal(f,dict(files=files,groups=4,size=192,seed=(1<<44)+secrets.randbits(38),
           goal="Final vs initial, first phase, no recurrence, deployed feature generator. Entire output must match. Also check new width and mechanisms. Count all distinct questions."))
    s=read(f)
    require(files==s["files"],"version drift")
    return s

def batches(s):
    for group,data,target in stream(s):
        x,z,r,q=data
        yield "new",group,x,z,q,target[0],torch.ones_like(q[:,:,0],dtype=torch.bool)
    for group,kind in enumerate(GROUPS):
        for j in range(0,s["size"],32):
            x,z,q,y=sample(kind,s["seed"]+13371+j+group*1000)
            valid=~(x[:,:,None]==q[:,None]).all(3).any(1)
            yield "transfer",group,x,z,q,y,valid

@torch.inference_mode()
def run(s):
    torch.set_num_threads(2)
    models={"cold":GraphStream().net.eval()}
    for j in (0,7):
        f=P/f"stage-{j}.pt"
        require(sha(f)==read(D/"log.json")[j]["sha"],"training")
        models["early" if j==0 else "graph"]=GraphStream.load(f).net.eval()
    f=B/"stage-7.pt"
    require(sha(f)==read(A/"log.json")[-1]["snapshot"],"training")
    models["deployed"]=LearningEngine(f).teacher
    out={}
    for tag,group,x,z,q,_,mask in batches(s):
        values={k:m(x,z,q)for k,m in models.items()}
        values["reset"]=models["graph"](x,z,q,erase_latent=True)
        for k,v in values.items():
            code=(v>0).long()@(1<<torch.arange(v.size(2)))
            out.setdefault(tag,{}).setdefault(k,[]).extend(code.tolist())
    seal(R/"lock.json",dict(version=key(s),answers=seal(G/"answers.json",out)))

def grade(s):
    require(read(R/"lock.json")==dict(version=key(s),answers=sha(G/"answers.json")),"lock")
    output=read(G/"answers.json")
    report={}
    for panel,arms in output.items():
        labels,valid=map(torch.cat,zip(*[(y,m)for name,_,_,_,_,y,m in batches(s)if name==panel]))
        actual=(labels>0).long()@(1<<torch.arange(labels.size(2)))
        hits={k:(torch.tensor(t)==actual)&valid for k,t in arms.items()}
        stats={}
        for k,v in hits.items():
            stats[k]=dict(exact=int(v.sum()),total=int(valid.sum()),omitted=int((~valid).sum()),
                families=v.reshape(s["groups"],-1).sum(1).tolist(),
                graph_gains=int((hits["graph"]&~v).sum()),graph_losses=int((v&~hits["graph"]).sum()))
        report[panel]=stats
        print(panel,{k:round(v["exact"]/v["total"],4)for k,v in stats.items()})
    seal(R/"scores.json",report)

if __name__=="__main__":
    s=plan()
    if sys.argv[1]=="run":run(s)
    grade(s)
