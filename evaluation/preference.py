"""Replay actual choices. Owner rows from the held participants never enter fitting."""
from __future__ import annotations

from collections import defaultdict, Counter
import math
import sys
import time
import numpy as np
from .freeze import *
from forma.mind import Mind,sigmoid
from forma.taste import Panel,fit_hint,text_style,camera,style_input
from forma.taste_data import ratings,literary,comparisons
from forma.train import Comparison
from forma.review import consider,Artifact


def panel(domain,count):
    suffix=""if count==50 else f"-{count}"
    return Panel.from_model(domain,MODELS/f"taste-{domain}{suffix}.npz")


def materials(domain):
    extra={}
    if domain=="writing":
        styles,training,dev,test,info,overlap=literary()
        seen=defaultdict(list)
        fit=[]
        validation=[]
        for row in test:
            seen[row[0]].append(row)
        for who,rows in seen.items():
            ordered=sorted(rows,key=lambda r:key(["separate",int(r[1])]))
            query=ordered[8:]
            taboo={v[1]//2 for v in query}
            fit.extend([v for v in ordered[:8]if not overlap[v[1]//2]&taboo])
            validation.extend(query)
        require(not set(v[0]for v in training+dev)&set(seen),"Reader leak")
    else:
        styles,values,categories,groups,side,(a,b,c),info=ratings(domain)
        fit=list(comparisons(values,categories,groups,side==0,c,8,92654))
        validation=list(comparisons(values,categories,groups,side==1,c,12,7929))
        # Privileged reference. Ratings from earlier people on the very same held items.
        observed=values[a]
        pop=observed.sum(0)/np.maximum(1,(observed>0).sum(0))
        extra["pop"]=pop
        if domain=="visual":
            from repeated import setup
            x,y,*_=setup()
            extra.update(x=x,y=y)
        require(not set(groups[side==0])&set(groups[side==1]),"Item group leak")
    return styles,fit,validation,info,extra


def center_probability(model,domain,styles,a,b):
    v=model.read("prefer",style_input(domain,styles[[a,b]]))
    return float(sigmoid((v.logits[0]-v.logits[1])/2))


def metric(y,p):
    return np.where(abs(p-.5)<1.e-7,.5,((p>.5)==(y>0)).astype(float))


def group_interval(values,owners):
    ids,index=np.unique(owners,return_inverse=True)
    total=np.bincount(index,weights=values)
    quantity=np.bincount(index)
    r=np.random.default_rng(180)
    samples=[]
    for i in range(10):
        draws=r.integers(len(ids),size=(120,len(ids)))
        samples.append(total[draws].sum(1)/quantity[draws].sum(1))
    return np.quantile(np.hstack(samples),[.025,.975]).tolist()


def measure(domain):
    started=time.perf_counter()
    styles,fit,held,info,extra=materials(domain)
    people,a,b,gold=np.array(held,dtype=int).T
    active=np.unique(people)
    support=defaultdict(list)
    for row in fit:
        support[row[0]].append(row)
    truth=gold.copy()
    # The query indices were sampled independent of preference, including ties.
    predictions={}
    details={}
    sources={}
    for name in ("shared","separate","local"):
        m=Mind()if name=="shared"else Comparison(name)
        sources[name]=m.identity
        cache={}
        pred=[]
        for i,j in zip(a,b):
            if (i,j)not in cache:
                cache[i,j]=center_probability(m,domain,styles,i,j)
            pred.append(cache[i,j])
        predictions[name]=np.array(pred)
    if "pop"in extra:
        predictions["privileged_popularity"]=sigmoid(extra["pop"][a]-extra["pop"][b])
    if domain=="visual":
        predictions["other_reaction_same_person"]=sigmoid(extra["x"][people,a]-extra["x"][people,b])
    for n in (1,12,50):
        opinions=panel(domain,n)
        sources[str(n)]=opinions.identity
        owners={}
        for owner in active:
            scope=key([domain,int(owner)])
            memory=None
            for _,i,j,y in support[owner]:
                reply={-1:"second",0:"tie",1:"first"}[y]
                memory=opinions.revise(memory,styles[i],styles[j],reply,scope)
            owners[owner]=np.asarray(opinions.initial(memory,scope)["mass"])
        mass=np.stack([owners[i]for i in people])
        rotated=dict(zip(active,np.roll(active,1)))
        wrong=np.stack([owners[rotated[i]] for i in people])
        pair=np.stack([opinions.likelihood(styles[i],styles[j])for i,j in zip(a,b)])
        before=pair@opinions.prior
        revised=(mass*pair).sum(1)
        other=(wrong*pair).sum(1)
        predictions[f"prior{n}"]=before
        predictions[f"after{n}"]=revised
        predictions[f"joint{n}"]=(revised+predictions["shared"])*.5
        if n==50:
            predictions["joint_cold"]=(before+predictions["shared"])*.5
            predictions["swapped"]=other
            predictions["joint_swapped"]=(other+predictions["shared"])*.5
            var=np.var(pair,axis=0)
            details.update(average_dissent=float(pair.std(1).mean()),
                           changing=int(np.sum((revised>.5)!=(before>.5))),
                           movers=int(np.sum(np.abs(revised-before)>.025)))
            # The deployed pair path must give the same number as this larger batched replay.
            idx=0
            owner=people[idx]
            state=opinions.initial(None,"parity")
            state.update(mass=owners[owner].tolist())
            check=opinions.assess(Mind(),styles[[a[idx],b[idx]]],[[0]*6]*2,"parity",state)
            require(abs(check["estimate"][0]-predictions["joint50"][idx])<.00001,"Wrong comparison")
    path=DATA/f"taste-{domain}.npz"
    from forma.mind import pack
    pack(path,owner=people,left=a,right=b,**predictions)
    keep=truth!=0
    selected=people[keep]
    agreements={name:metric(truth[keep],v[keep])for name,v in predictions.items()}
    avg={k:float(values.mean())for k,values in agreements.items()}
    comparisons0={}
    for x,y in (("after50","prior50"),("after50","after12"),("joint50","joint_cold"),
              ("joint50","joint_swapped"),("joint50","shared"),("joint50","joint12")):
        gap=agreements[x]-agreements[y]
        comparisons0[x+" minus "+y]=dict(change=float(gap.mean()),interval=group_interval(gap,selected))
    if domain=="visual":
        y=extra["y"]
        target=y[people,a]-y[people,b]
        subset=target!=0
        details["second_reaction_only"]={name:float(metric(target[subset],v[subset]).mean())for name,v in predictions.items()}
        details["second_reaction_n"]=int(subset.sum())
    counts=dict(sampled=len(held),ties=int((~keep).sum()),pairs=int(keep.sum()),owners=len(np.unique(selected)),
                supported=len(set(selected)&set(support)),history=len(fit))
    print(domain,counts,"shared,12,50",*[round(avg[j],4)for j in ("shared","joint12","joint50")],flush=True)
    stamp("taste-"+domain,dict(summary=avg,comparisons=comparisons0,counts=counts,details=details,history=info,
                     materials=sources,wall=time.perf_counter()-started),{"predictions":path})


def direct():
    front=STUDY/"raw/front"
    sites={}
    for f in ["screens.json","screens-review.json"]:
        data=read(front/f)
        require(sha(STUDY/"screen.cjs")==data["code"],"Changed viewport evidence")
        sites.update(data["rows"])
    raw=read(HUMAN/"raw/unmarked.json")
    mind=Mind()
    results=[]
    for r in raw:
        view=r["kind"]
        values=[]
        available=True
        names=[]
        for item in (r["a"],r["b"]):
            if view=="visual":
                route=sites.get("outputs/"+r["project"]+"/"+item,[None])[0]
                if not route:
                    available=False
                    break
                screen=front/"screens"/(route+".png")
                manifest=read(screen.with_suffix(".json"))
                require(manifest["route"]==route and sha(screen)==manifest["image"],"Wrong viewport")
                values.append(Artifact("page",screen.read_bytes()))
                names.append(route)
            else:
                values.append(Artifact("unit",item.encode()))
        row=dict(id=r["id"],project=r["project"],domain=view,observed=available,predictions={})
        if available:
            prompt=r.get("prompt","")
            _,opinion=consider(mind,panel(view,50),values,prompt,"cold")
            row["predictions"]=dict(joint=opinion["estimate"][0],shared=opinion["shared"][0],panel=opinion["personal"][0])
            if view=="code":
                row["predictions"]["longer"]=.5+.5*float(np.sign(len(r["a"])-len(r["b"])))
                row["predictions"]["shorter"]=1-row["predictions"]["longer"]
            row["assets"]=names
        results.append(row)
    path=DATA/"independent-choice.json"
    seal(path,results)
    labels=read(HUMAN/"raw/sealed.json")
    require(set(labels)=={r["id"]for r in results},"Missing preference labels")
    report={}
    for kind in ("visual","code"):
        group=[r for r in results if r["domain"]==kind]
        available=[r for r in group if r["observed"]]
        summary={}
        for name in available[0]["predictions"]:
            guesses=np.asarray([r["predictions"][name]for r in available])
            truth=np.asarray([labels[r["id"]]for r in available])
            passed=metric(truth,guesses)
            summary[name]=dict(correct=float(passed.sum()),accuracy=float(passed.mean()),
                    interval=group_interval(passed,np.array([r["project"]for r in available])))
        report[kind]=dict(total=len(group),measured=len(available),summary=summary)
        print(kind,len(group),len(available),{k:t["correct"] for k,t in summary.items()})
    stamp("direct",report,dict(choices=path))


if __name__=="__main__":
    frozen()
    for domain in sys.argv[1:] or ["direct","code","visual","writing"]:
        if domain=="direct":
            direct()
        else:
            measure(domain)
