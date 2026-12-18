"""Independent confirmation. Lock actions from every continuous checkpoint before evaluating."""
from evaluation.coordinate_trial import cases,DOMAINS,LIB,paired,packed
from discovery.general_memory import deployed,Stream,torch,D,P
from discovery.orthogonal_evidence import PersistentCoordinates
from evaluation.orthogonal_fit import load
from discovery.verified_coordinates import guarded,checkpoint,VerifiedCoordinates
from forma.paths import *
import numpy as np,secrets,sys
R=D/"orthogonal-trial"
G=P/"orthogonal-trial"

def plan():
    path=R/"protocol.json"
    files={f:sha(HOME/f)for f in ("evaluation/orthogonal_trial.py","discovery/orthogonal_evidence.py","evaluation/orthogonal_fit.py","results/coordinate-v1/orthogonal/log.json","discovery/verified_coordinates.py","discovery/continuous_coordinates.py","results/coordinate-v1/protected/log.json","evaluation/coordinate_trial.py",
        "evaluation/shared_world.py","evaluation/relation_trial.py","evaluation/consequence_trial.py","discovery/general_memory.py",
        "discovery/coordinate_policy.py","discovery/coordinate_network.py","discovery/latent_judge.py","discovery/latent_coordinates.py",
        "discovery/coordinate_stream.py","discovery/emergent_field.py","results/coordinate-v1/stream/log.json",
        "results/coordinate-v1/general/lock.json","results/coordinate-v1/adaptive/2400.json")}
    if not path.exists():
        seed=lambda:(1<<62)+(1<<61)+(1<<59)+(1<<58)+secrets.randbits(51)
        jobs=dict(original=read(HOME/"results/experience/confirm/protocol.json")["jobs"]["original"],
                  software=[[k,seed()]for k in sorted(LIB)for _ in range(64)])
        for k in ("fresh_1","fresh_2","fresh_3","fresh_4","alternate"):
            jobs[k]=[[w,seed()]for w in DOMAINS for _ in range(256)]
        seeds=[v for t,l in jobs.items() if t!="original" for _,v in l]
        require(len(set(seeds))==len(seeds),"duplicate seeds")
        seal(path,dict(files=files,jobs=jobs,goal="Final monotone checkpoint vs previous default. Require >5 points and zero lost wins across fresh V1. Compare all stages against the first and controls. Record all individual lost wins and revoked promotions. No stage selection."))
    s=read(path)
    require(s["files"]==files,"versions")
    return s

@torch.inference_mode()
def run(s):
    torch.set_num_threads(3)
    app=VerifiedCoordinates()
    earlier=deployed()
    persistent=PersistentCoordinates(app.model,load(7))
    machines=[load(i)for i in range(8)]
    reversible=checkpoint()
    output={}
    for tag,jobs in s["jobs"].items():
        public=[data[0]for w,data in cases(tag,jobs)]
        record={}
        for i in range(0,len(public),32):
            data=[torch.tensor(np.stack(t),dtype=torch.float32)for t in zip(*public[i:i+32])]
            values=app.model.features(*data)
            v={k:values[k]for k in ("previous","initial","relaxed","field")}
            v["earlier_stream"]=earlier.decisions(values)
            v["reversible"]=guarded(reversible,values)
            for j,m in enumerate(machines):
                v[str(j)]=m.act(values)
                if j:require(not ((v[str(j-1)]!=v["initial"])&(v[str(j-1)]!=v[str(j)])).any(),"decision reversed")
            if i==0:
                require(torch.equal(app.model.core.choose(*data),v["initial"]) and
                    torch.equal(persistent.choose(*data),v["7"]),"restart")
            for name,val in v.items():record.setdefault(name,[]).extend(val.tolist())
            for name in ("base","projected","adaptive"):record.setdefault(name,[]).extend(packed(values[name]))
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
        measures={}
        for k in ("base","projected","adaptive"):
            exact=np.asarray(arms.pop(k))==actual
            measures[k]=dict(exact=int(exact.sum()),n=int(exact.size),domains={t:int(exact[w==t].sum())for t in sorted(set(w))})
        hits={k:labels[np.arange(len(v)),v].astype(int)for k,v in arms.items()}
        result={}
        for k,v in hits.items():
            d=v-hits["previous"]
            result[k]=dict(total=int(v.sum()),n=len(v),wins=int((d>0).sum()),losses=int((d<0).sum()),
                    domains={t:int(v[w==t].sum())for t in sorted(set(w))})
            if tag.startswith("fresh"):fresh.setdefault(k,[]).extend(v)
        scores[tag]=dict(actions=result,measurements=measures,omitted=len(s["jobs"][tag])-len(truth))
        print(tag,{k:v["total"]for k,v in result.items() if k in ("previous","initial","field","relaxed","0","7","reversible")},flush=True)
    metrics={}
    for left,right in [("initial","previous"),("7","previous"),("7","initial"),("7","0"),("7","earlier_stream"),("reversible","7"),("relaxed","previous"),("field","previous")]:
        metrics[left+"-"+right]=paired(np.array(fresh[left])-np.array(fresh[right]))
    scores["steps"]={}
    for prefix in ("",):
        for i in range(1,8):
            a,b=np.array(fresh[prefix+str(i-1)]),np.array(fresh[prefix+str(i)])
            scores["steps"][prefix+str(i)]=dict(gained=int((b>a).sum()),lost=int((b<a).sum()))
    scores["totals"]={k:int(sum(v))for k,v in fresh.items()}
    scores["paired"]=metrics
    print(metrics)
    seal(R/"scores.json",scores)
if __name__=="__main__":
    s=plan()
    if sys.argv[1]=="run":run(s)
    if sys.argv[1]!="design":grade(s)
