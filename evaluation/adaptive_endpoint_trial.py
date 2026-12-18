from evaluation.experience_stream import additional,sample,NEW
from evaluation.bridge_data import train
from evaluation.terminal_fit import tensors
from discovery.adaptive_endpoint_process import adaptive_fit,AdaptiveProcess
from forma.paths import *
import numpy as np,torch,io,sys,secrets
D=HOME/"results/continuity-v2/revision"
P=STATE/"continuity-v2/revision"
def design():
    path=D/"design.json"
    files=[sha(q)for q in [__file__,HOME/"discovery/adaptive_endpoint_process.py",HOME/"results/continuity-v2/protocol.json",HOME/"results/experience/stream/design.json"]]
    if not path.exists():
        seal(path,dict(files=files,systems=read(HOME/"results/experience/stream/design.json")["systems"]+
            [[k,secrets.randbits(51)+(1<<56)]for k in NEW for _ in range(10)],
            goal="60 prior contexts plus 60 new. Equal budget 2048. Exact 12 steps, paired interventions. No regressions in original six-family means."))
    s=read(path)
    require(s["files"]==files,"versions")
    return s
def run(s):
    torch.set_num_threads(3)
    systems=s["systems"]
    count=np.zeros(len(systems),int)
    def random_sensor(ids,lo,hi):
        count[ids.numpy()]+=hi-lo
        return [tensors([(*inputs,y)for i in ids for inputs,y in [additional(*systems[i],(lo//4,hi//4),t)]])for t in range(3,7)]
    def matched_sensor(ids):
        count[ids.numpy()]+=1280
        return tuple(map(tensors,zip(*(train(*systems[i],512,768)for i in ids))))
    model,rates=adaptive_fit(len(systems),random_sensor,matched_sensor)
    require(np.all(count==2048),"incorrect budget")
    file=P/"revision.pt"
    buf=io.BytesIO()
    torch.save(model.state(),buf)
    atomic(file,buf.getvalue())
    again=AdaptiveProcess.restore(torch.load(file,map_location="cpu",weights_only=True))
    x,a=tensors([sample(k,i,160,12,True)[0]for k,i in systems])
    prediction=again.forecast(x,a)
    require(torch.equal(prediction,model.forecast(x,a)),"restart")
    out=dict(routes=model.indices.tolist(),confidence=rates.tolist(),pred=((prediction>0).long()@(1<<torch.arange(6))).tolist())
    seal(D/"lock.json",dict(version=key(s),answers=seal(P/"answers.json",out),model=sha(file)))
def grade(s):
    require(read(D/"lock.json")==dict(version=key(s),answers=sha(P/"answers.json"),model=sha(P/"revision.pt")),"lock")
    output=read(P/"answers.json")
    y=np.stack([sample(k,i,160,12,True)[1]for k,i in s["systems"]])
    actual=(y>0).astype(int)@(1<<np.arange(6))
    report={}
    for name,l,h in [("old",0,60),("new",60,120)]:
        hit=actual[l:h]==np.array(output["pred"][l:h])
        changed=actual[l:h,:160]!=actual[l:h,160:]
        both=hit[:,:160]&hit[:,160:]
        r=dict(exact=float(hit.mean()),both=float(both[changed].mean()),specialized=sum(l<=i<h for i in output["routes"]),
               worlds=dict(zip(NEW,hit.mean(1).reshape(len(NEW),-1).mean(1).tolist())))
        if name=="old":
            prior=actual[:60]==read(STATE/"experience/stream/answers.json")["2048"]
            r.update(wins=int((hit&~prior).sum()),losses=int((~hit&prior).sum()),previous=float(prior.mean()))
        print(name,r)
        report[name]=r
    seal(D/"scores.json",report)
if __name__=="__main__":
    s=design()
    if sys.argv[1]=="run":run(s)
    grade(s)
