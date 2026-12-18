"""Blind paired comparison with the last V1 release. No training on scored contexts."""
from evaluation.coordinate_trial import cases,DOMAINS,LIB,paired,packed
from evaluation.autonomous_stream import D,P,torch,LearningEngine
from discovery.basis_policy import ForecastPolicy
from forma.paths import *
import numpy as np,secrets,sys
R=D/"general"
G=P/"general"

def plan():
    files={f:sha(HOME/f)for f in ("evaluation/autonomous_general.py","evaluation/shared_world.py",
         "evaluation/relation_trial.py","evaluation/consequence_trial.py","discovery/basis_policy.py",
         "discovery/learning_engine.py","discovery/autonomous_learning.py","evaluation/autonomous_stream.py","discovery/adaptive_basis.py","discovery/growing_basis.py","discovery/online_basis.py","discovery/continual_policy.py",
         "results/basis-stream/autonomous/log.json","results/coordinate-v1/release/protocol.json")}
    path=R/"protocol.json"
    if not path.exists():
        seed=lambda:(1<<62)+(1<<60)+(1<<57)+(1<<55)+secrets.randbits(51)
        jobs=dict(original=read(HOME/"results/experience/confirm/protocol.json")["jobs"]["original"],
                  software=[[k,seed()] for k in sorted(LIB)for _ in range(64)])
        for k in ("fresh_1","fresh_2","fresh_3","fresh_4","alternate"):
            jobs[k]=[[w,seed()]for w in DOMAINS for _ in range(256)]
        seeds=[v for t,l in jobs.items() if t!="original" for _,v in l]
        require(len(set(seeds))==len(seeds),"duplicate seeds")
        seal(path,dict(files=files,jobs=jobs,goal="Compare deployed policy with prior neural V1 release. Require more than one point and zero lost wins over four fresh panels. Other arms diagnostic."))
    s=read(path)
    require(s["files"]==files,"versions")
    return s

@torch.inference_mode()
def run(s):
    torch.set_num_threads(2)
    f=P/"stage-7.pt"
    require(sha(f)==read(D/"log.json")[-1]["snapshot"],"training")
    engine=LearningEngine(f)
    policy=engine.policy
    net=engine.teacher
    require(net is not None,"no successful release")
    out={}
    for tag,jobs in s["jobs"].items():
        public=[data[0]for w,data in cases(tag,jobs)]
        record={}
        for i in range(0,len(public),24):
            data=[torch.tensor(np.stack(t),dtype=torch.float32)for t in zip(*public[i:i+24])]
            result=policy.assess(net,*data)
            result["deployed"]=engine.choose(*data)
            if i==0:
                require(torch.equal(policy.base.choose(*data),result["previous"]),"control")
                require(engine.action_model is not None or torch.equal(result["deployed"],result["previous"]),"release")
            for k in ("previous","raw","guarded","loose","deployed"):record.setdefault(k,[]).extend(result[k].tolist())
            for k in ("baseline","effects"):record.setdefault(k,[]).extend(packed(result[k]))
        out[tag]=record
        print(tag,flush=True)
    seal(R/"lock.json",dict(version=key(s),answers=seal(G/"answers.json",out)))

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
        for key_name in ("baseline","effects"):
            exact=np.asarray(arms.pop(key_name))==actual
            measures[key_name]=dict(n=int(exact.size),exact=int(exact.sum()),
                domains={t:int(exact[w==t].sum())for t in sorted(set(w))})
        hits={k:labels[np.arange(len(v)),v].astype(int)for k,v in arms.items()}
        result={}
        for k,v in hits.items():
            d=v-hits["previous"]
            result[k]=dict(total=int(v.sum()),n=len(v),wins=int((d>0).sum()),losses=int((d<0).sum()),
                    domains={t:int(v[w==t].sum())for t in sorted(set(w))})
            if tag.startswith("fresh"):fresh.setdefault(k,[]).extend(v)
        scores[tag]=dict(actions=result,measurements=measures,omitted=len(s["jobs"][tag])-len(truth))
        print(tag,{k:v["total"]for k,v in result.items()},flush=True)
    scores["totals"]={k:int(sum(v))for k,v in fresh.items()}
    scores["paired"]={k:paired(np.array(v)-np.asarray(fresh["previous"]))for k,v in fresh.items()if k!="previous"}
    print(scores["paired"])
    seal(R/"scores.json",scores)
if __name__=="__main__":
    s=plan()
    if sys.argv[1]=="run":run(s)
    if sys.argv[1]!="design":grade(s)
