"""V1. No probes or test-time rule search. Separate context training from frozen neural transfer."""
from evaluation.intent_field_general import design as old_design,case,encode,DOMAINS,neural,load_joint,weights,Metric
from discovery.terminal import Terminal,F,torch
from discovery.endpoints import Endpoints
from forma.paths import *
import numpy as np,secrets,sys
D=HOME/"results/terminal/general"
P=STATE/"terminal/general"
def design():
    path=D/"design.json"
    files=[sha(q)for q in [__file__,HOME/"discovery/terminal.py",HOME/"discovery/endpoints.py",HOME/"evaluation/shared_world.py",
                        HOME/"results/terminal/meta/train.json",STATE/"intent-field/metric/3000.pt"]]
    if not path.exists():
        seal(path,dict(files=files,jobs=dict(original=old_design()["jobs"]["original"],fresh=[
            [k,secrets.randbits(51)+(1<<53)]for k in DOMAINS for _ in range(256)]),
            primary="meta3000 vs joint, fixed original and fresh. Same 32 examples only. Recurrent product trained from scratch separately on visible examples as diagnostic. No true query effects."))
    s=read(path)
    require(s["files"]==files,"version")
    return s
def recurrent(x,y,q):
    # V1 has no time boundaries. Use a constant conditioning vector over three latent updates.
    m=Terminal(len(x),8,12,"product")
    opt=torch.optim.AdamW(m.parameters(),lr=.025)
    def forward(a):
        return m(a.new_zeros(len(a),a.shape[1],8),a[:,:,None,:].expand(-1,-1,3,-1))
    for j in range(80):
        loss=F.softplus(-forward(x)*y).mean((1,2)).sum()
        opt.zero_grad()
        loss.backward()
        opt.step()
    with torch.no_grad():return forward(q)
def run(s,stage):
    torch.set_num_threads(3)
    torch.manual_seed(50210)
    judge=weights("metric",3000,Metric)
    old=load_joint()
    models={}
    if stage=="transfer":
        for j in (500,1500,3000):
            f=P.parent/f"meta/{j}.pt"
            require(sha(f)==read(D.parent/f"meta/{j}.json")["sha"],"weights")
            m=Endpoints()
            m.load_state_dict(torch.load(f,map_location="cpu",weights_only=True))
            models["meta"+str(j)]=m.eval()
    out={}
    for tag,jobs in s["jobs"].items():
        data=list(map(np.stack,zip(*(case(*j)[0]for j in jobs))))
        results={}
        if stage=="local":results["joint"]=neural(old,data)
        for i in range(0,len(jobs),40):
            x,z,r,q=[torch.tensor(t[i:i+40],dtype=torch.float32)for t in data]
            effects={}
            if stage=="local":effects["recurrent"]=recurrent(x,z,q)
            with torch.no_grad():
                for name,m in models.items():effects[name]=m(x,z,q)
                for name,v in effects.items():
                    logits=judge.predict(z,r,r,torch.tanh(v*.5))
                    picks=logits.sigmoid().prod(2).argmax(1)
                    results.setdefault(name,[]).extend(encode(int(j),a.numpy())for j,a in zip(picks,v))
        out[tag]=results
    seal(D/f"{stage}.json",dict(spec=key(s),answers=seal(P/f"{stage}.json",out)))
def grade(s):
    answers={}
    for stage in ["local","transfer"]:
        require(read(D/f"{stage}.json")==dict(spec=key(s),answers=sha(P/f"{stage}.json")),"predictions")
        for t,v in read(P/f"{stage}.json").items():answers.setdefault(t,{}).update(v)
    report={}
    for tag,jobs in s["jobs"].items():
        truth=[case(*j)[1]for j in jobs]
        report[tag]={}
        for k,records in answers[tag].items():
            hits=[int(y[j].all())for (j,_),(z,y)in zip(records,truth,strict=True)]
            exact=np.mean([np.equal(pred,encode(0,z)[1])for (_,pred),(z,_)in zip(records,truth,strict=True)])
            report[tag][k]=dict(total=sum(hits),exact=float(exact),domains={d:sum(h for h,(w,_)in zip(hits,jobs)if d==w)for d in DOMAINS})
        print(tag,{k:v["total"]for k,v in report[tag].items()})
    seal(D/"scores.json",report)
if __name__=="__main__":
    s=design()
    if sys.argv[1]=="grade":grade(s)
    else:run(s,sys.argv[1])
