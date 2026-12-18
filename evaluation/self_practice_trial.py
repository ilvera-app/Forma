"""Compare a learning-progress curriculum with fixed random practice."""
from discovery.self_practice import Practice,lesson
from evaluation.graph_check import batches
from forma.paths import *
import secrets,sys,torch

P=STATE/"basis-stream/teacher"
D=HOME/"results/basis-stream/teacher"
ARMS=("fixed","adaptive")
def plan():
    f=D/"protocol.json"
    files=[sha(q)for q in (__file__,HOME/"discovery/self_practice.py",HOME/"discovery/autonomous_learning.py",
           HOME/"discovery/learning_engine.py",HOME/"discovery/online_basis.py",HOME/"discovery/adaptive_basis.py",
           HOME/"discovery/growing_basis.py",HOME/"evaluation/graph_check.py")]
    if not f.exists():
        seal(f,dict(files=files,n=360,groups=4,size=192,seed=(1<<51)+secrets.randbits(38),
         goal="Compare final students, equal batch count and observation budgets. Same initial weights, lesson random numbers and first parameters. Require >1 point on new and shifted mechanisms to credit adaptive practice."))
    s=read(f)
    require(files==s["files"],"version drift")
    return s

def train(arm,s):
    torch.set_num_threads(2)
    require(arm in ARMS,"arm")
    file=P/arm/"trial.pt"
    m=Practice(file,cold=True,adaptive=arm=="adaptive")
    log=[]
    for i in range(s["n"]//120):
        for event in m.run(120):pass
        require(m.model.last_review==m.model.updates,"missing review")
        snapshot=P/arm/f"phase-{i}.pt"
        atomic(snapshot,file.read_bytes())
        m=Practice(file)
        row=dict(batch=m.step,sha=sha(snapshot),seen=m.model.student.worlds,
                 location=m.location.tolist(),mean_gain=sum(g for b,g in m.trace)/len(m.trace),
                 review=m.model.log[-1])
        log.append(row)
        print(arm,m.step,row["location"],row["mean_gain"],flush=True)
    seal(D/arm/"log.json",log)

def data(s):
    for name,g,x,z,q,y,mask in batches(s):yield name,x,z,q,y,mask
    for j in range(32):
        x,z,r,u=lesson(j,torch.zeros(2),seed=s["seed"]+131,batch=24)
        yield "practice",x[:,:32],z[:,:32],x[:,32:40],z[:,32:40],torch.ones(24,8,dtype=torch.bool)

@torch.inference_mode()
def run(s):
    torch.set_num_threads(2)
    nets={}
    for arm in ARMS:
        for i,row in enumerate(read(D/arm/"log.json")):
            f=P/arm/f"phase-{i}.pt"
            require(sha(f)==row["sha"],"training")
            m=Practice(f)
            nets[arm+str(i)]=m.model.student.net.eval()
    out={}
    for name,x,z,q,_,_ in data(s):
        for k,m in nets.items():
            value=m(x,z,q)
            pred=(value>0).long()@(1<<torch.arange(value.size(2)))
            out.setdefault(name,{}).setdefault(k,[]).extend(pred.tolist())
    seal(D/"lock.json",dict(version=key(s),answers=seal(P/"answers.json",out),
                         training=[sha(D/arm/"log.json")for arm in ARMS]))

def grade(s):
    require(read(D/"lock.json")==dict(version=key(s),answers=sha(P/"answers.json"),
                                    training=[sha(D/arm/"log.json")for arm in ARMS]),"lock")
    scores={}
    truth={}
    for name,x,z,q,y,mask in data(s):
        truth.setdefault(name,[]).append(((y>0).long()@(1<<torch.arange(y.size(2))),mask))
    for name,arms in read(P/"answers.json").items():
        y,ok=map(torch.cat,zip(*truth[name]))
        scores[name]={}
        hits={k:(torch.tensor(v)==y)&ok for k,v in arms.items()}
        for k,v in hits.items():
            scores[name][k]=dict(n=int(ok.sum()),exact=int(v.sum()),rate=float(v.sum()/ok.sum()),
                                  gains=int((hits["adaptive2"]&~v).sum()),losses=int((~hits["adaptive2"]&v).sum()))
        print(name,{k:round(o["rate"],4)for k,o in scores[name].items()})
    seal(D/"scores.json",scores)
if __name__=="__main__":
    s=plan()
    if sys.argv[1] in ARMS:train(sys.argv[1],s)
    if sys.argv[1]=="run":run(s)
    if sys.argv[1] in ("run","grade"):grade(s)
