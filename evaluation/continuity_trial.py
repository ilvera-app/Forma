"""Freeze a paired comparison on known and new mechanisms before measuring transfer."""
from .bridge_data import train,queries,observe,NEW
from .experience_fit import model
from .terminal_fit import tensors
from discovery.continuity import Continuity,learn,direct,torch
from forma.paths import *
import numpy as np,secrets,time,sys,io

D=HOME/"results/continuity-v2"
P=STATE/"continuity-v2"
FAMILIES=NEW+("braid","carousel","odometer")
def plan():
    f=D/"protocol.json"
    hashes={q:sha(HOME/q)for q in ["discovery/continuity.py","discovery/phase_consistency.py",
        "discovery/endpoint_bridge.py","evaluation/bridge_data.py","evaluation/experience_unseen.py",
        "evaluation/continuity_trial.py","state/experience/2400.pt"]}
    if not f.exists():
        seal(f,dict(files=hashes,systems=[[name,secrets.randbits(51)+(1<<59)]for name in FAMILIES for _ in range(8)],
             n=192,horizons=[1,12,24],total=2048,goal="12-step exact and changed pair. Both counter and mixer over 90%. Fixed 2048 endpoints. Unlabelled routing. No credit for enhanced acquisition on V1."))
    s=read(f)
    require(s["files"]==hashes,"changed")
    return s
def iid(name,i,t):
    rng=np.random.default_rng(i+99991+t)
    x=rng.integers(2,size=(512,6)).astype(bool)
    a=rng.integers(2,size=(512,t,4)).astype(bool)
    return 2.*x-1,2.*a-1,observe(name,i,x,a)
def data(s):
    short,long=map(tensors,zip(*(train(k,i,512,768)for k,i in s["systems"])))
    raw=[tensors([iid(k,i,t)for k,i in s["systems"]])for t in range(3,7)]
    subset=[tuple(t[:,:192]for t in row)for row in raw]
    require(short[0].shape[1]+long[0].shape[1]+sum(row[0].shape[1]for row in subset)==s["total"],"wrong budget")
    return short,long,raw,subset
def run(s):
    torch.set_num_threads(3)
    start=time.monotonic()
    short,long,raw,subset=data(s)
    rule=model()
    with torch.random.fork_rng(devices=[]):
        baseline=direct(rule,raw)
    fitted=learn(rule,short,long,subset)
    print("seconds",time.monotonic()-start,flush=True)
    file=P/"context.pt"
    buf=io.BytesIO()
    torch.save(fitted.state_dict(),buf)
    atomic(file,buf.getvalue())
    m=Continuity(len(s["systems"]),6,4)
    m.load_state_dict(torch.load(file,map_location="cpu",weights_only=True))
    output={}
    with torch.no_grad():
        for t in s["horizons"]:
            x,a=tensors([queries(i,s["n"],t)for k,i in s["systems"]])
            x,a=x*2-1,a*2-1
            v=m.votes(x,a)
            out=dict(original=baseline(x,a),reduced=v[...,0],bridge=v[...,1],phase=v[...,2],pooled=m(x,a))
            output[t]={k:((u>0).long()@(1<<torch.arange(6))).tolist()for k,u in out.items()}
    seal(D/"lock.json",dict(version=key(s),answers=seal(P/"answers.json",output),checkpoint=sha(file)))
def grade(s):
    require(read(D/"lock.json")==dict(version=key(s),answers=sha(P/"answers.json"),checkpoint=sha(P/"context.pt")),"lock")
    answers=read(P/"answers.json")
    stats={}
    for t in s["horizons"]:
        n=s["n"]
        truth=np.stack([observe(k,i,*queries(i,n,t))for k,i in s["systems"]])
        actual=(truth>0).astype(int)@(1<<np.arange(6))
        diff=actual[:,:n]!=actual[:,n:]
        out={}
        for arm,pred in answers[str(t)].items():
            hit=actual==np.array(pred)
            both=hit[:,:n]&hit[:,n:]
            out[arm]={}
            for name in (*FAMILIES,"all"):
                mask=np.array([k==name or name=="all"for k,i in s["systems"]])
                changed=diff[mask]
                out[arm][name]=dict(n=int(hit[mask].size),correct=int(hit[mask].sum()),exact=float(hit[mask].mean()),
                    paired=int(changed.sum()),both=int(both[mask][changed].sum()),
                    by_context=hit[mask].mean(1).tolist())
        stats[t]=out
        print(t,{k:[round(v[d]["exact"],3)for d in ["counter","mixer","all"]]for k,v in out.items()})
    seal(D/"scores.json",stats)
if __name__=="__main__":
    s=plan()
    if sys.argv[1]=="run":run(s)
    grade(s)
