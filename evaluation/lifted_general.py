"""V1. No probes or test-time rule search. Separate context training from frozen neural transfer."""
from evaluation.intent_field_general import design as old_design,case,encode,DOMAINS,neural,load_joint,weights,Metric
from discovery.terminal import Terminal,F,torch
from discovery.latent_transition import Lifted
from evaluation.terminal_general import design as base
from forma.paths import *
import numpy as np,secrets,sys
D=HOME/"results/terminal/transfer"
P=STATE/"terminal/transfer"
def design():
    old=base()
    f=D/"protocol.json"
    files=[sha(__file__),sha(HOME/"discovery/latent_transition.py"),key(old)]
    if not f.exists():
        seal(f,dict(files=files,jobs=dict(**old["jobs"],replica=[
            [k,secrets.randbits(51)+(1<<54)]for k in DOMAINS for _ in range(256)]),
            goal="Independent V1 replication, same product and lifted neural adaptation on the same input without probes."))
    s=read(f)
    require(s["files"]==files,"version")
    return s
def recurrent(x,y,q,mode):
    # V1 has no time boundaries. Use a constant conditioning vector over three latent updates.
    m=Lifted(len(x),8,12)if mode=="lifted"else Terminal(len(x),8,12,"product")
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
    out={}
    for tag,jobs in s["jobs"].items():
        data=list(map(np.stack,zip(*(case(*j)[0]for j in jobs))))
        results={}
        if stage=="product":results["joint"]=neural(old,data)
        for i in range(0,len(jobs),40):
            x,z,r,q=[torch.tensor(t[i:i+40],dtype=torch.float32)for t in data]
            effects={}
            effects[stage]=recurrent(x,z,q,stage)
            with torch.no_grad():
                for name,v in effects.items():
                    logits=judge.predict(z,r,r,torch.tanh(v*.5))
                    picks=logits.sigmoid().prod(2).argmax(1)
                    results.setdefault(name,[]).extend(encode(int(j),a.numpy())for j,a in zip(picks,v))
        out[tag]=results
    seal(D/f"{stage}.json",dict(spec=key(s),answers=seal(P/f"{stage}.json",out)))
def grade(s):
    answers={}
    for stage in ["product","lifted"]:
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
    elif sys.argv[1]!="design":run(s,sys.argv[1])
