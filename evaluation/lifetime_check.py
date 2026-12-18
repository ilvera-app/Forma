"""Independent time-ordered measurements of all deployed snapshots."""
from evaluation.lifetime_stream import D,P,records,STAGES
from discovery.learning_engine import LearningEngine
from discovery.basis_policy import ForecastPolicy
from forma.paths import *
import numpy as np,torch,secrets,sys
R=D/"check"
G=P/"check"

def plan():
    path=R/"protocol.json"
    files=[sha(q)for q in (__file__,HOME/"evaluation/lifetime_stream.py",HOME/"discovery/learning_engine.py",
                          HOME/"discovery/basis_policy.py",D/"log.json")]
    if not path.exists():
        seal(path,dict(files=files,seed=(1<<40)+secrets.randbits(38),groups=4,size=192,
            goal="Final deployed vs previous deployed action and effects. Compare first vs last. Require >1 point and no losses to claim improvement without forgetting."))
    s=read(path)
    require(s["files"]==files,"versions")
    return s

def stream(s):
    for group in range(s["groups"]):
        for j in range(0,s["size"],24):
            x,z,r=records(group,s["seed"]+j,48)
            ids=[i for i in range(len(x)) if len(x[i].unique(dim=0))==40][:24]
            require(len(ids)==24,"not enough distinct rows")
            x,z,r=[v[ids] for v in (x,z,r)]
            yield group,(x[:,:32],z[:,:32],r[:,:32],x[:,32:]),(z[:,32:],r[:,32:])

@torch.inference_mode()
def run(s):
    torch.set_num_threads(2)
    models={}
    for i,rec in enumerate(read(D/"log.json")):
        path=P/f"stage-{i}.pt"
        require(sha(path)==rec["snapshot"],"training")
        m=LearningEngine(path)
        if rec["accepted"] or i==STAGES-1:models[str(i+1)]=m.teacher
    models["student"]=m.student.net.eval()
    live=m.policy
    result={}
    for i,(group,data,_) in enumerate(stream(s)):
        x,z,r,q=data
        ref=live.context(*data)
        h={}
        base=live.base.model.core.prior.encoder(x,z,q)
        h["prior_field"]=live.base.model.field(x,z,q,base)
        h["prior"]=ref[2]
        actions={"prior":ref[0]}
        for k,model in models.items():
            value=live.assess(model,*data,reference=ref)
            h[k]=value["effects"]
            actions[k]=value["guarded"]
            actions[k+"_raw"]=value["raw"]
        if i==0:
            require(torch.equal(m.choose(*data),actions[str(STAGES)]),"deployment mismatch")
        for table,preds in ((h,"effects"),(actions,"actions")):
            for k,v in table.items():
                output=v if preds=="actions"else (v>0).long()@(1<<torch.arange(8))
                result.setdefault(preds,{}).setdefault(k,[]).extend(output.tolist())
    seal(R/"lock.json",dict(version=key(s),answers=seal(G/"answers.json",result)))

def grade(s):
    require(read(R/"lock.json")==dict(version=key(s),answers=sha(G/"answers.json")),"lock")
    output=read(G/"answers.json")
    z,r=[torch.cat(items)for items in zip(*(labels for _,_,labels in stream(s)))]
    actual=(z>0).long()@(1<<torch.arange(8))
    success=(r>0).all(-1)
    report={}
    for kind,values in output.items():
        def hit(rows):
            if kind=="effects":return torch.as_tensor(rows)==actual
            return success[torch.arange(len(success)),rows]
        hits={k:hit(v)for k,v in values.items()}
        deployed=hits[str(STAGES)]
        totals={}
        for k,v in hits.items():
            totals[k]=dict(correct=int(v.sum()),n=v.numel(),accuracy=float(v.float().mean()),
                 families=v.reshape(s["groups"],-1).sum(1).tolist(),
                 gained_by_last=int((deployed&~v).sum()),lost_by_last=int((v&~deployed).sum()))
        report[kind]=totals
        print(kind,{k:v["correct"]for k,v in totals.items()})
    report["opportunities"]=dict(n=len(success),any_success=int(success.any(-1).sum()),
            nontrivial=int((success.any(-1)&~success.all(-1)).sum()))
    seal(R/"scores.json",report)
if __name__=="__main__":
    s=plan()
    if sys.argv[1]=="run":run(s)
    grade(s)
