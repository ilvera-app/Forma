"""Independent attribution test. No invocation of the deterministic decoder on this path."""
from evaluation.coordinate_trial import cases,DOMAINS,LIB,paired,packed
from evaluation.implicit_fit import D,P,gate,net,torch
from forma.paths import *
import numpy as np,secrets,sys
R=D/"general"
G=P/"general"

def plan():
    path=R/"protocol.json"
    files={f:sha(HOME/f)for f in ("evaluation/implicit_trial.py","evaluation/implicit_fit.py",
        "evaluation/shared_world.py","evaluation/relation_trial.py","evaluation/consequence_trial.py",
        "discovery/implicit_coordinates.py","discovery/coordinate_policy.py","discovery/latent_coordinates.py",
        "discovery/coordinate_network.py","discovery/emergent_field.py","discovery/orthogonal_evidence.py",
        "results/coordinate-v1/implicit/trust.json","results/coordinate-v1/implicit/log.json")}
    if not path.exists():
        seed=lambda:(1<<62)+(1<<61)+(1<<59)+(1<<58)+(1<<57)+secrets.randbits(51)
        jobs=dict(original=read(HOME/"results/experience/confirm/protocol.json")["jobs"]["original"],
                  software=[[k,seed()]for k in sorted(LIB)for _ in range(64)])
        for k in ("fresh_1","fresh_2","fresh_3","fresh_4","alternate"):
            jobs[k]=[[w,seed()]for w in DOMAINS for _ in range(256)]
        seeds=[v for t,l in jobs.items() if t!="original" for _,v in l]
        require(len(set(seeds))==len(seeds),"duplicate seeds")
        seal(path,dict(files=files,jobs=jobs,goal="Test neural decoding without interval-based filtering. Final evidence state vs frozen, >5 points and zero lost wins over four fresh panels. All other arms diagnostic."))
    s=read(path)
    require(s["files"]==files,"versions")
    return s

@torch.inference_mode()
def run(s):
    torch.set_num_threads(3)
    m=net()
    states=[gate(i)for i in range(8)]
    output={}
    for tag,jobs in s["jobs"].items():
        public=[data[0]for w,data in cases(tag,jobs)]
        record={}
        for i in range(0,len(public),32):
            data=[torch.tensor(np.stack(t),dtype=torch.float32)for t in zip(*public[i:i+32])]
            values,info,forecasts=m.proposals(*data)
            for j,state in enumerate(states):
                values[str(j)]=state.act(info)
                if j:require(not ((values[str(j-1)]!=values["guarded"])&(values[str(j-1)]!=values[str(j)])).any(),"reversal")
            for name,val in values.items():record.setdefault(name,[]).extend(val.tolist())
            record.setdefault("effects",[]).extend(packed(forecasts[2]))
            record.setdefault("confidence",[]).extend((forecasts[3]>=.95).tolist())
        output[tag]=record
        print(tag,flush=True)
    seal(R/"lock.json",dict(version=key(s),answers=seal(G/"answers.json",output)))

def grade(s):
    require(read(R/"lock.json")==dict(version=key(s),answers=sha(G/"answers.json")),"lock")
    scores={}
    fresh={}
    for tag,arms in read(G/"answers.json").items():
        truth=[(w,c[1])for w,c in cases(tag,s["jobs"][tag])]
        w=np.asarray([name for name,_ in truth])
        labels=np.stack([r.all(1)for _,(z,r) in truth])
        actual=(np.stack([z for _,(z,r) in truth])>0)@(1<<np.arange(8))
        exact=np.asarray(arms.pop("effects"))==actual
        conf=np.asarray(arms.pop("confidence"))
        measures=dict(exact=int(exact.sum()),n=int(exact.size),confident=int(conf.sum()),errors=int((conf&~exact).sum()),
            domains={t:int(exact[w==t].sum())for t in sorted(set(w))})
        hits={k:labels[np.arange(len(v)),v].astype(int)for k,v in arms.items()}
        result={}
        for k,v in hits.items():
            d=v-hits["previous"]
            result[k]=dict(total=int(v.sum()),n=len(v),wins=int((d>0).sum()),losses=int((d<0).sum()),
                    domains={t:int(v[w==t].sum())for t in sorted(set(w))})
            if tag.startswith("fresh"):fresh.setdefault(k,[]).extend(v)
        scores[tag]=dict(actions=result,measurements=measures,omitted=len(s["jobs"][tag])-len(truth))
        print(tag,{k:v["total"]for k,v in result.items() if not k.isdigit() or k in ("0","7")},flush=True)
    metrics={}
    for left,right in [("guarded","previous"),("7","previous"),("7","guarded"),("7","0"),("expanded","previous"),("loose","previous")]:
        metrics[left+"-"+right]=paired(np.array(fresh[left])-np.array(fresh[right]))
    scores["totals"]={k:int(sum(v))for k,v in fresh.items()}
    scores["steps"]={}
    for i in range(1,8):
        a,b=np.array(fresh[str(i-1)]),np.array(fresh[str(i)])
        scores["steps"][str(i)]=dict(gained=int((b>a).sum()),lost=int((b<a).sum()))
    scores["paired"]=metrics
    print(metrics)
    seal(R/"scores.json",scores)
if __name__=="__main__":
    s=plan()
    if sys.argv[1]=="run":run(s)
    if sys.argv[1]!="design":grade(s)
