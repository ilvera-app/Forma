"""Independent attribution test. All arms have identical context. Score every ablation."""
from evaluation.coordinate_trial import cases,DOMAINS,paired
from evaluation.orthogonal_fit import load
from discovery.orthogonal_evidence import PersistentCoordinates,torch
from discovery.latent_coordinates import discover,interval
from evaluation.coordinate_fit import checkpoint
from forma.paths import *
import numpy as np,secrets,sys
D=HOME/"results/coordinate-v1/controls"
P=STATE/"coordinate-v1/controls"

def design():
    path=D/"design.json"
    files=[sha(q)for q in (__file__,HOME/"evaluation/shared_world.py",HOME/"evaluation/relation_trial.py",
        HOME/"discovery/latent_coordinates.py",HOME/"discovery/coordinate_policy.py",HOME/"discovery/orthogonal_evidence.py",
        D.parent/"orthogonal/log.json",D.parent/"reader-0.json")]
    if not path.exists():
        seed=lambda:(1<<62)+(1<<61)+(1<<57)+secrets.randbits(51)
        seal(path,dict(files=files,jobs={tag:[[w,seed()]for w in DOMAINS for _ in range(256)]
            for tag in ("new","alternate")},goal="How much does new neural training add above the same algebra with the frozen goal reader? Never select a release by these scores."))
    s=read(path)
    require(s["files"]==files,"versions")
    return s

@torch.inference_mode()
def run(s):
    torch.set_num_threads(2)
    app=PersistentCoordinates(evidence=load())
    m=app.model.core
    raw=checkpoint(0)
    out={}
    for tag,jobs in s["jobs"].items():
        public=[c[0]for w,c in cases(tag,jobs)]
        arms={}
        for i in range(0,len(public),32):
            x,z,r,q=[torch.tensor(np.stack(t),dtype=torch.float32)for t in zip(*public[i:i+32])]
            values=app.model.features(x,z,r,q)
            old=values["previous"]
            code=discover(x,z,q)
            exact=interval(code,z)
            mask=exact.ne(0).all(2)
            frozen=m.prior.goals.predict(z,r,r,exact)
            votes=torch.stack([frozen,m.judge.predict(z,r,exact)],-1)
            untrained=raw(code,z,values["base"]).sign()
            pred=values["projected"].sign()
            def supported(y):return (y==exact).all(2)
            def allow(v,a):return m.guard(old,v,a,0.,0.)
            result=dict(previous=old,algebra=allow(frozen.unsqueeze(3),mask),with_judge=allow(votes,mask),
                with_reader=allow(frozen.unsqueeze(3),supported(pred)),random_reader=allow(votes,supported(untrained)),
                both=values["relaxed"],initial=values["initial"],final=app.evidence.act(values))
            for k,v in result.items():arms.setdefault(k,[]).extend(v.tolist())
            pack=lambda v:((v>0).long()@(1<<torch.arange(8))).tolist()
            for k,v in (("latent",pred),("analytic",exact),("untrained",untrained),("prior",values["base"])):
                rows=pack(v)
                if k=="analytic":
                    rows=torch.where(mask,torch.tensor(rows),-1).tolist()
                arms.setdefault("effects_"+k,[]).extend(rows)
        out[tag]=arms
        print(tag,flush=True)
    seal(D/"lock.json",dict(version=key(s),answers=seal(P/"answers.json",out)))
def grade(s):
    require(read(D/"lock.json")==dict(version=key(s),answers=sha(P/"answers.json")),"lock")
    scores={}
    for tag,arms in read(P/"answers.json").items():
        truth=[case[1] for _,case in cases(tag,s["jobs"][tag])]
        r=np.stack([r.all(1)for z,r in truth])
        y=(np.stack([z for z,r in truth])>0)@(1<<np.arange(8))
        hits={k:r[np.arange(len(v)),v].astype(int)for k,v in arms.items() if not k.startswith("effects_")}
        effects={k:int((np.array(v)==y).sum())for k,v in arms.items() if k.startswith("effects_")}
        actions={k:int(v.sum())for k,v in hits.items()}
        scores[tag]=dict(n=len(y),actions=actions,exact=effects,delta=paired(hits["final"]-hits["algebra"]),
            errors={k:int((v<hits["previous"]).sum())for k,v in hits.items()})
        print(tag,scores[tag])
    seal(D/"scores.json",scores)
if __name__=="__main__":
    s=design()
    if sys.argv[1]=="run":run(s)
    grade(s)
