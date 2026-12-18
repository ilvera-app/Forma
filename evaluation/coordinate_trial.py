"""Fixed V1, fresh paired V1, alternate rules and independent NumPy actions."""
from evaluation.coordinate_fit import D,P,prior,checkpoint
from evaluation.coordinate_judge_fit import load as judge
from evaluation.experience_confirm import packet,DOMAINS,library,LIB
from evaluation.transport_general import load as earlier
from discovery.coordinate_policy import Coordinates
from forma.paths import *
import numpy as np,torch,sys,secrets
R=D/"general"
G=P/"general"

def panels(seed):
    original=read(HOME/"results/experience/confirm/protocol.json")["jobs"]["original"]
    jobs={"original":original,"software":[[k,seed()] for k in sorted(LIB)for _ in range(64)]}
    for panel in ("fresh_a","fresh_b","alternate"):
        jobs[panel]=[[k,seed()]for k in DOMAINS for _ in range(256)]
    other=[j for t in jobs if t!="original"for k,j in jobs[t]]
    require(len(set(other))==len(other),"overlap")
    return jobs

def design():
    path=R/"protocol.json"
    files={f:sha(HOME/f)for f in ("evaluation/coordinate_trial.py","evaluation/shared_world.py","evaluation/relation_trial.py",
        "evaluation/consequence_trial.py","evaluation/coordinate_fit.py","evaluation/coordinate_judge_fit.py",
        "discovery/latent_coordinates.py","discovery/coordinate_policy.py","discovery/coordinate_network.py",
        "discovery/coordinate_practice.py","discovery/latent_judge.py","discovery/transfer_memory.py",
        "state/experience/partner.pt","state/coordinate-v1/reader-1800.pt","state/coordinate-v1/judge-3200.pt")}
    if not path.exists():
        seal(path,dict(files=files,jobs=panels(lambda:(1<<62)+(1<<60)+secrets.randbits(51)),
            goal="Live vs previous neural default on two fresh V1 panels. Require >5 percentage points and zero lost wins. Report earlier experimental transfer and all diagnostic arms. No checkpoint selection."))
    s=read(path)
    require(s["files"]==files,"versions")
    return s

def cases(tag,jobs):
    for j in jobs:
        case=library(*j)if tag=="software"else packet(tag,j)
        if case is not None:yield j[0],case

def model():
    return Coordinates(prior(),checkpoint(1800),judge(3200)).eval()

def packed(z):
    return ((z>0).long()@(1<<torch.arange(8))).tolist()

@torch.inference_mode()
def run(s):
    torch.set_num_threads(3)
    m=model()
    control=earlier()
    result={}
    for tag,jobs in s["jobs"].items():
        public=[case[0]for _,case in cases(tag,jobs)]
        arms={}
        for i in range(0,len(public),32):
            data=[torch.tensor(np.stack(t),dtype=torch.float32)for t in zip(*public[i:i+32])]
            values,signs,ok,code=m.policy(*data,diagnostics=True)
            values["transfer"]=control.choose(*data)
            if i==0:require(torch.equal(m.choose(*data),values["live"]),"runtime")
            for k,v in values.items():arms.setdefault(k,[]).extend(v.tolist())
            arms.setdefault("pred",[]).extend(packed(signs))
            arms.setdefault("ok",[]).extend(ok.tolist())
            arms.setdefault("ranks",[]).extend(torch.stack([code.initial,code.stage1,code.rank],1).tolist())
        result[tag]=arms
        print(tag,flush=True)
    seal(R/"lock.json",dict(version=key(s),answers=seal(G/"answers.json",result)))

def paired(diff):
    v=np.asarray(diff)
    rng=np.random.default_rng(411)
    ci=np.quantile(rng.choice(v,(5000,len(v))).mean(1),[.025,.975])
    return dict(n=len(v),delta=float(v.mean()),ci=ci.tolist(),wins=int((v>0).sum()),losses=int((v<0).sum()))

def grade(s):
    require(read(R/"lock.json")==dict(version=key(s),answers=sha(G/"answers.json")),"lock")
    scores={}
    diffs={}
    for tag,arms in read(G/"answers.json").items():
        truth=[(w,c[1])for w,c in cases(tag,s["jobs"][tag])]
        worlds=np.array([w for w,_ in truth])
        good=np.stack([r.all(1)for _,(z,r)in truth])
        actual=(np.stack([z for _,(z,r)in truth])>0)@(1<<np.arange(8))
        verified=np.asarray(arms.pop("ok"))
        effects=np.asarray(arms.pop("pred"))==actual
        ranks=np.asarray(arms.pop("ranks"))
        hits={k:good[np.arange(len(truth)),v].astype(int)for k,v in arms.items()}
        result={}
        for k,v in hits.items():
            d=v-hits["previous"]
            result[k]=dict(total=int(v.sum()),n=len(v),wins=int((d>0).sum()),losses=int((d<0).sum()),
                domains={w:int(v[worlds==w].sum())for w in sorted(set(worlds))})
            if tag.startswith("fresh"):diffs.setdefault(k,[]).extend(d)
        if tag.startswith("fresh"):diffs.setdefault("live_vs_transfer",[]).extend(hits["live"]-hits["transfer"])
        diag={}
        for w in sorted(set(worlds)):
            ids=worlds==w
            diag[w]=dict(ranks=ranks[ids].mean(0).tolist(),exact=int(effects[ids].sum()),
                checked=int(verified[ids].sum()),wrong=int((verified[ids]&~effects[ids]).sum()))
        scores[tag]=dict(actions=result,representation=diag,omitted=len(s["jobs"][tag])-len(truth))
        print(tag,{k:v["total"] for k,v in result.items()},flush=True)
    scores["paired"]={k:paired(v)for k,v in diffs.items()}
    print(scores["paired"]["live"])
    seal(R/"scores.json",scores)
if __name__=="__main__":
    s=design()
    if sys.argv[1]=="run":run(s)
    if sys.argv[1]!="design":grade(s)
