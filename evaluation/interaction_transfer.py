"""Independent consequences, no adaptation. Same predictor for temporal and software data."""
from evaluation.interaction_fit import Stream,torch,D,P
from evaluation.consequence_trial import LIB,library
from evaluation.bridge_data import system
from evaluation.experience_unseen import NEW,sample
from forma.paths import *
import secrets,sys,numpy as np
R=D/"unseen"
G=P/"unseen"

def design():
    p=R/"protocol.json"
    files=[sha(v) for v in (__file__,HOME/"evaluation/consequence_trial.py",
        HOME/"evaluation/experience_unseen.py",HOME/"discovery/interaction_stream.py",D/"log.json")]
    if not p.exists():
        seal(p,dict(files=files,software=[[name,(1<<61)+secrets.randbits(51)]for name in sorted(LIB)for _ in range(64)],
            stream=[[name,(1<<61)+secrets.randbits(51),t]for name in NEW for t in (3,4,5,6)for _ in range(32)],
            goals="Last committed version vs frozen, all exact final vectors and software actions. No extra measurements."))
    s=read(p)
    require(s["files"]==files,"versions")
    return s

def packet(key,j):
    if key=="software":return library(*j)
    name,i,t=j
    (x,a),y=sample(name,i,40,t,False)
    u=np.concatenate([x,a.reshape(40,-1)],1)
    if len(np.unique(u,axis=0))!=40:return None
    return (u[:32],y[:32],None,u[32:]),(y[32:],None)

@torch.inference_mode()
def run(s):
    torch.set_num_threads(2)
    require(read(D/"log.json")[-1]["version"]==sha(P/"step-7.pt"),"model")
    m=Stream.load(P/"step-7.pt").net.eval()
    out={}
    for name in ("software","stream"):
        results={}
        rows=[(idx,z[0])for idx,j in enumerate(s[name])for z in [packet(name,j)] if z is not None]
        for lo in range(0,len(rows),32):
            # Batch across equal widths only.
            group=rows[lo:lo+32]
            for width in sorted({z[0].shape[1] for _,z in group}):
                block=[(idx,z)for idx,z in group if z[0].shape[1]==width]
                x,y,r,q=[torch.tensor(np.stack(t),dtype=torch.float32) if t[0] is not None else None
                    for t in zip(*(z for idx,z in block))]
                require(not (x[:,:,None]==q[:,None]).all(-1).any(),"overlap")
                ctx,base=m.features(x,y,q)
                logits={"previous":base,"live":base+m.delta(ctx,q,base)}
                choices=m.compare(x,y,r,q,{"live":m.delta})if r is not None else None
                for pos,(idx,z)in enumerate(block):
                    results[str(idx)]={k:[int(choices[k][pos].argmax()) if choices else None,
                        (v[pos]>0).int().tolist()] for k,v in logits.items()}
        out[name]=results
    seal(R/"lock.json",dict(version=key(s),answers=seal(G/"answers.json",out)))

def grade(s):
    require(read(R/"lock.json")==dict(version=key(s),answers=sha(G/"answers.json")),"lock")
    report={}
    for name,answers in read(G/"answers.json").items():
        hits={}
        for idx,j in enumerate(s[name]):
            z=packet(name,j)
            if z is None:
                require(str(idx)not in answers,"invalid example")
                continue
            y,r=z[1]
            for k,(a,p) in answers[str(idx)].items():
                exact=(np.array(p)==(y>0)).all(1)
                for tag in ("all",j[0]):
                    hits.setdefault(tag,{}).setdefault(k,[]).extend(exact)
                    if r is not None:hits.setdefault("actions/"+tag,{}).setdefault(k,[]).append(r[a].all())
        scores={}
        for tag,v in hits.items():
            left,right=np.asarray(v["previous"]),np.asarray(v["live"])
            scores[tag]=dict(n=len(left),previous=int(left.sum()),live=int(right.sum()),
                wins=int((right&~left).sum()),losses=int((left&~right).sum()))
        report[name]=dict(omitted=len(s[name])-len(answers),scores=scores)
        print(name,scores["all"],scores.get("actions/all"))
    seal(R/"scores.json",report)
if __name__=="__main__":
    s=design()
    if sys.argv[1]=="run":run(s)
    grade(s)
