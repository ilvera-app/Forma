"""Independent fixed-input V1. Only public context and anonymous questions enter the model."""
from evaluation.experience_confirm import packet,DOMAINS
from evaluation.interaction_fit import D,P,Stream
from forma.paths import *
import numpy as np,torch,sys,secrets
R=D/"general"
G=P/"general"
def design():
    path=R/"protocol.json"
    files=[sha(q)for q in [__file__,HOME/"discovery/interaction_stream.py",HOME/"discovery/continual_core.py",D/"protocol.json",HOME/"evaluation/shared_world.py",HOME/"evaluation/relation_trial.py"]]
    if not path.exists():
        orig=read(HOME/"results/experience/confirm/protocol.json")["jobs"]["original"]
        seal(path,dict(files=files,jobs=dict(original=orig,**{name:[[w,(1<<60)+secrets.randbits(51)]for w in DOMAINS for _ in range(256)]
            for name in ("fresh_a","fresh_b","alternate")}),goal="Last committed version vs frozen, paired two fresh V1 panels. Require >5 points and zero lost wins for no forgetting."))
    s=read(path)
    require(s["files"]==files,"versions")
    return s
@torch.inference_mode()
def run(s):
    torch.set_num_threads(2)
    models={}
    for i,rec in enumerate(read(D/"log.json")):
        path=P/f"step-{i}.pt"
        require(sha(path)==rec["version"],"training")
        m=Stream.load(path)
        if rec["accepted"]or i==7:models[str(i)]=m.net.delta.eval()
    out={}
    for tag,jobs in s["jobs"].items():
        result={}
        for i in range(0,len(jobs),32):
            data=[torch.tensor(np.stack(t),dtype=torch.float32)for t in zip(*(packet(tag,j)[0]for j in jobs[i:i+32]))]
            x,z,r,q=data
            require(not (x[:,:,None]==q[:,None]).all(3).any(),"query visible")
            arms=m.net.compare(x,z,r,q,models)
            for k,v in arms.items():
                result.setdefault(k,[]).extend(v.argmax(1).tolist())
        out[tag]=result
        print(tag,flush=True)
    seal(R/"lock.json",dict(version=key(s),answers=seal(G/"answers.json",out),log=sha(D/"log.json")))
def grade(s):
    require(read(R/"lock.json")==dict(version=key(s),answers=sha(G/"answers.json"),log=sha(D/"log.json")),"lock")
    report={}
    differences=[]
    for tag,arms in read(G/"answers.json").items():
        jobs=s["jobs"][tag]
        outcomes=[packet(tag,j)[1][1]for j in jobs]
        hits={k:np.array([int(y[a].all())for a,y in zip(actions,outcomes,strict=True)])for k,actions in arms.items()}
        result={}
        for k,v in hits.items():
            delta=v-hits["previous"]
            result[k]=dict(total=int(v.sum()),wins=int((delta>0).sum()),losses=int((delta<0).sum()),
                domains={name:int(sum(h for h,(w,_)in zip(v,jobs)if w==name))for name in DOMAINS})
        if tag.startswith("fresh"):differences.extend(hits["7"]-hits["previous"])
        report[tag]=result
        print(tag,{k:v["total"]for k,v in result.items()})
    diff=np.array(differences)
    report["paired"]=dict(delta=float(diff.mean()),ci=np.quantile(np.random.default_rng(411).choice(diff,(5000,len(diff))).mean(1),[.025,.975]).tolist(),
        wins=int((diff>0).sum()),losses=int((diff<0).sum()))
    print(report["paired"])
    seal(R/"scores.json",report)
if __name__=="__main__":
    s=design()
    if sys.argv[1]=="run":run(s)
    if sys.argv[1]!="design":grade(s)
