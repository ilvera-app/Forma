from evaluation.experience_fit import model,P,D
from evaluation.association_train import restore
from evaluation.terminal_general import design as base,Metric,weights,case,neural,load_joint,DOMAINS,encode
from evaluation.relation_trial import unfamiliar
from discovery.world_memory import WorldMemory,torch
from forma.paths import *
import numpy as np,sys,secrets,io
def protocol():
    path=D/"general-design.json"
    files=[sha(q)for q in [__file__,HOME/"discovery/world_memory.py",HOME/"discovery/associative.py",
            HOME/"discovery/experience.py",D/"train.json",D/"encoder/train.json",HOME/"evaluation/shared_world.py",
            HOME/"evaluation/relation_trial.py",STATE/"intent-field/metric/3000.pt"]]
    if not path.exists():
        seal(path,dict(files=files,jobs=dict(original=base()["jobs"]["original"],**{tag:[
            [k,secrets.randbits(51)+(1<<59)]for k in DOMAINS for _ in range(256)]
            for tag in ["fresh","alternate"]}),primary="Frozen associative model 2600 vs joint on original and fresh. "
                "No extra observations or query effects. Require at least 5 point gain on fresh without any family decline. "
                "Separate alternate panel and learned update controls."))
    s=read(path)
    require(s["files"]==files,"versions")
    return s
def bundle():
    m=WorldMemory()
    m.encoder=restore()
    m.update=model()
    m.goals=weights("metric",3000,Metric)
    f=P/"world.pt"
    if not f.exists():
        buf=io.BytesIO()
        torch.save(m.state_dict(),buf)
        atomic(f,buf.getvalue())
    loaded=WorldMemory()
    loaded.load_state_dict(torch.load(f,map_location="cpu",weights_only=True))
    require(all(torch.equal(t,loaded.state_dict()[k])for k,t in m.state_dict().items()),"restored weights")
    seal(D/"world.json",dict(version=sha(f),parameters=sum(t.numel()for t in m.parameters()),sources=[
        sha(P/"encoder/2600.pt"),sha(P/"2400.pt"),sha(STATE/"intent-field/metric/3000.pt")]))
    return loaded.eval()
def packet(tag,j):
    return (unfamiliar if tag=="alternate"else case)(*j)
@torch.no_grad()
def run(s):
    torch.set_num_threads(2)
    m=bundle()
    old=load_joint()
    checkpoints={j:restore(j)for j in (0,500,1300)}
    out={}
    for tag,jobs in s["jobs"].items():
        data=list(map(np.stack,zip(*(packet(tag,j)[0]for j in jobs))))
        require(not (data[0][:,:,None]==data[3][:,None]).all(3).any(),"query exposed")
        results={"joint":neural(old,data)}
        for i in range(0,len(jobs),32):
            x,z,r,q=[torch.tensor(t[i:i+32],dtype=torch.float32)for t in data]
            effects={str(j):net(x,z,q)for j,net in checkpoints.items()}
            effects["2600"]=m.encoder(x,z,q)
            effects["updates"]=m.flat_update(x,z,q)
            for name,v in effects.items():
                scores=m.rate(z,r,v)
                results.setdefault(name,[]).extend(encode(int(j),a.numpy())for j,a in zip(scores.argmax(1),v))
        out[tag]=results
        print(tag,flush=True)
    seal(D/"general-lock.json",dict(spec=key(s),answers=seal(P/"general.json",out),model=sha(P/"world.pt")))
def grade(s):
    require(read(D/"general-lock.json")==dict(spec=key(s),answers=sha(P/"general.json"),model=sha(P/"world.pt")),"predictions")
    report={}
    for tag,arms in read(P/"general.json").items():
        jobs=s["jobs"][tag]
        truth=[packet(tag,j)[1]for j in jobs]
        report[tag]={}
        for name,rows in arms.items():
            hits=[int(y[j].all())for (j,_),(z,y)in zip(rows,truth,strict=True)]
            exact=np.mean([np.equal(pred,encode(0,z)[1])for (_,pred),(z,_)in zip(rows,truth)])
            report[tag][name]=dict(total=sum(hits),exact=float(exact),domains={k:sum(h for h,(w,_)in zip(hits,jobs)if w==k)for k in DOMAINS})
        print(tag,{k:v["total"]for k,v in report[tag].items()})
    seal(D/"general.json",report)
if __name__=="__main__":
    s=protocol()
    if sys.argv[1]=="run":run(s)
    if sys.argv[1]!="design":grade(s)
