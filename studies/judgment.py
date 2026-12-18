"""Same exposed comparisons as version one, with a higher information observation channel."""
from __future__ import annotations

from collections import defaultdict, Counter
import sys
import time
import numpy as np

from .views import get,DIR
from .observers import material
from evaluation.preference import materials,group_interval,metric,center_probability
from forma.perception import Population
from forma.joint import Joint
from forma.paths import MODELS,HOME,HUMAN,STUDY,STATE,read,sha,key,save,seal,require
from forma.mind import pack
from forma.taste import text_style,fit_hint,style_input
from forma.review import Artifact

REPORT=HOME/"results"/"perception"


def rating(domain):
    styles,history,held,meta,other=materials(domain)
    used=defaultdict(list)
    for r in history:
        used[r[0]].append(r)
    people,a,b,gold=np.array(held,dtype=int).T
    # Match the exact prior study sample and order rather than inventing new favorable pairs.
    old=STATE/"evaluation/first"/f"taste-{domain}.npz"
    old_report=read(HOME/"results/first"/f"taste-{domain}.json")
    require(sha(old)==old_report["files"]["predictions"],"Unknown initial predictions")
    with np.load(old,allow_pickle=False)as data:
        require(np.array_equal(people,data["owner"])and np.array_equal(a,data["left"])and np.array_equal(b,data["right"]),
                "Changed comparison cohort")
        estimates={"earlier":data["joint50"]}
        if "privileged_popularity"in data.files:
            estimates["privileged_popularity"]=data["privileged_popularity"]
    active=np.unique(people)
    # Once per unordered pair. No participant id is visible to the common network.
    shared=Joint()
    seen={}
    out=[]
    for i,j in zip(a,b):
        if (i,j)not in seen:
            seen[i,j]=center_probability(shared,domain,styles,i,j)
        out.append(seen[i,j])
    estimates["brief"]=np.array(out)
    params={}
    inputs=get(domain)
    details={}
    for n in (1,12,50):
        p=Population(domain,n)
        params[n]=p.identity
        x=p.coordinates(inputs)
        prior=p.prior
        memberships={}
        for owner in active:
            scope=key(["unfamiliar",domain,int(owner)])
            note=None
            for _,left,right,choice in used[owner]:
                note=p.revise(note,x[left],x[right],{-1:"second",0:"tie",1:"first"}[choice],scope)
            memberships[owner]=np.asarray(p.initial(note,scope)["mass"])
        guesses=p.likelihood(x[a],x[b])
        weights=np.stack([memberships[i]for i in people])
        mass=(guesses*weights).sum(1)
        joint=mass*(1-p.common)+p.common*estimates["brief"]
        estimates[f"prior{n}"]=guesses@prior
        estimates[f"personal{n}"]=mass
        estimates[f"joint{n}"]=joint
        if n==50:
            rotated=dict(zip(active,np.roll(active,1)))
            incorrect=np.stack([memberships[rotated[i]]for i in people])
            estimates["joint_wrong"]=(incorrect*guesses).sum(1)*(1-p.common)+p.common*estimates["brief"]
            estimates["joint_cold"]=estimates[f"prior{n}"]*(1-p.common)+p.common*estimates["brief"]
            index=0
            memory=p.initial(None,"parity")
            memory.update(mass=weights[index].tolist())
            result=p.assess(shared,styles[[a[index],b[index]]],[[0.]*6]*2,"parity",memory,
                          traits=x[[a[index],b[index]]])
            require(abs(result["estimate"][0]-joint[index])<1.e-5,"Single and bulk opinion differ")
            details=dict(typical_shift=float(np.abs(joint-estimates["joint_cold"]).mean()),
                         changed=int(((joint>.5)!=(estimates["joint_cold"]>.5)).sum()),
                         mean_disagreement=float(guesses.std(1).mean()),
                         votes_per_profile=float(np.mean(1./np.sum(weights*weights,axis=1))))
    output=DIR/f"held-{domain}.npz"
    pack(output,owner=people,left=a,right=b,**estimates)
    valid=gold!=0
    use=people[valid]
    correct={k:metric(gold[valid],scores[valid]) for k,scores in estimates.items()}
    avg={k:float(v.mean())for k,v in correct.items()}
    compare={}
    for k in ("earlier","joint1","joint12","joint_cold","joint_wrong","brief","privileged_popularity"):
        if k not in correct:
            continue
        diff=correct["joint50"]-correct[k]
        compare[k]=dict(gain=float(diff.mean()),interval=group_interval(diff,use))
    summary=dict(regular=avg,comparison=compare,properties=details,
                count=int(valid.sum()),people=int(len(np.unique(use))),ties=int((~valid).sum()),models=params,
                evidence=meta,prediction=sha(output),script=sha(__file__),status="retest")
    save(REPORT/f"personal-{domain}.json",summary)
    print(domain,"pairs",summary["count"],"people",summary["people"],{k:round(p,4)for k,p in avg.items()},flush=True)


def screenshots():
    base=STUDY/"raw/front"
    files={}
    for name in ("","-review"):
        pin=read(STUDY/f"signals{name}.json")
        file=base/f"features{name}.npz"
        require(sha(file)in pin.values(),"Image features changed")
        with np.load(file,allow_pickle=False) as data:
            for tag,measurement in zip(data["ids"],data["signals"]):
                files[str(tag)]=measurement
    mapping={}
    for suffix in ("","-review"):
        mapping.update(read(base/f"screens{suffix}.json")["rows"])
    return base,mapping,files


def direct(domain):
    brain=Joint()
    model=Population(domain)
    if domain=="visual":
        from PIL import Image
        base,sites,files=screenshots()
    sample=[r for r in read(HUMAN/"raw/unmarked.json") if r["kind"]==domain]
    choices=[]
    for r in sample:
        items=[]
        visual=[]
        for text in [r["a"],r["b"]]:
            if domain=="code":
                items.append(Artifact("unit",text.encode()))
            else:
                tag=sites["outputs/"+r["project"]+"/"+text][0]
                image=base/"screens"/(tag+".png")
                manifest=read(image.with_suffix(".json"))
                require(sha(image)==manifest["image"],"Unverified viewport")
                items.append(Artifact("viewport",image.read_bytes()))
                with Image.open(image)as pic:
                    tiny=np.asarray(pic.convert("RGB").resize((16,12),Image.Resampling.BOX)).astype("f").reshape(-1)/255.
                visual.append([*files[tag],tiny])
        styles,notes=zip(*(v.traits(domain,r.get("prompt",""))for v in items))
        if domain=="visual":
            traits=model.coordinates([np.stack(k)for k in zip(*visual)])
        else:
            traits=model.traits([item.raw for item in items])
        decision=model.assess(brain,styles,notes,"unfamiliar",traits=traits)
        choices.append(dict(id=r["id"],observations=[digest_asset(a)for a in items],
                         ratings={n:decision[n][0]for n in ("estimate","personal","shared")}))
    path=DIR/f"direct-{domain}.json"
    save(path,choices)
    labels=read(HUMAN/"raw/sealed.json")
    y=np.array([labels[c["id"]]for c in choices])
    result={}
    for name in choices[0]["ratings"]:
        p=np.array([c["ratings"][name]for c in choices])
        correct=metric(y,p)
        result[name]=dict(correct=float(correct.sum()),agreement=float(correct.mean()))
    save(REPORT/f"direct-{domain}.json",dict(n=len(choices),scores=result,model=model.identity,
         submitted=sha(path),script=sha(__file__),labels=sha(HUMAN/"raw/sealed.json")))
    print(domain,"direct",len(choices),result,flush=True)


def digest_asset(item):
    return item.summary()["content"]


if __name__=="__main__":
    for job in sys.argv[1:]:
        if job.startswith("direct-"):
            direct(job.split("-")[1])
        else:
            rating(job)
