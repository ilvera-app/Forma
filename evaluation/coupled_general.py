from evaluation.intent_field_general import *
from discovery.consequence_gate import Gate,Forecast,Coupled
R=D/"coupled-trial"
F=P/"coupled-trial"
@torch.inference_mode()
def trial(s):
    torch.set_num_threads(3)
    c=weights("coupled",2400,Coupled)
    g=weights("metric",3000,Metric)
    m=Forecast(g,c,weights("gate",500,Gate))
    answers={}
    for tag,jobs0 in s["jobs"].items():
        data=list(map(np.stack,zip(*(case(*j)[0]for j in jobs0))))
        out={}
        for i in range(0,len(jobs0),16):
            x,z,r,q=[torch.tensor(t[i:i+16],dtype=torch.float32)for t in data]
            effect=m.predict(x,z,z,q)
            logits=torch.tanh(effect*.5)
            for name,states in {"coupled":c.predict(x,z,z,q),"adaptive":effect,"metric":g.predict(x,z,z,q)}.items():
                v=g.predict(z,r,r,torch.tanh(states*.5))
                choice=v.sigmoid().prod(2).argmax(1)
                out.setdefault(name,[]).extend(encode(int(j),a.numpy())for j,a in zip(choice,states))
        answers[tag]=out
    seal(R/"general-lock.json",dict(version=sha(__file__),spec=key(s),answers=seal(F/"general.json",answers)))
def score(s):
    require(read(R/"general-lock.json")==dict(version=sha(__file__),spec=key(s),answers=sha(F/"general.json")),"lock")
    arms=read(F/"general.json")
    result={}
    for tag,jobs0 in s["jobs"].items():
        truth=[case(*j)[1]for j in jobs0]
        result[tag]={}
        for k,records in arms[tag].items():
            hits=[int(y[j].all())for (j,_),(z,y)in zip(records,truth,strict=True)]
            exact=np.mean([np.equal(pred,encode(0,z)[1])for (_,pred),(z,_)in zip(records,truth,strict=True)])
            result[tag][k]=dict(total=sum(hits),exact=float(exact),domains={d:sum(h for h,(w,_)in zip(hits,jobs0)if d==w)for d in DOMAINS})
        print(tag,result[tag])
    seal(R/"general.json",result)
if __name__=="__main__":
    s=design()
    if sys.argv[1]=="run":trial(s)
    score(s)
