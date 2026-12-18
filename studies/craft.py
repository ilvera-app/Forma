"""Frozen comparison on screens from apps outside the learning group."""
from __future__ import annotations

from collections import Counter
import sys
import numpy as np
from scipy.stats import rankdata

from . import screens,gauge,sight,screen_sensor
from .screens import LOCAL,OUT,COLUMNS,grades,ids
from .screen_sensor import signals
from forma.mind import pack
from forma.paths import require,read,digest,key,sha,seal

OPTIONS={
    "low_level":["simple","color"],
    "fixed":["common"],
    "prior":["prior"],
    "modes":["views"],
    "spatial":["common","local"],
    "combined":["common","local","simple","color","views"]
}
BOUNDS=[10,10,10,5,5]
CANDIDATES={"spatial","combined"}


def rank(x,y):
    mask=np.isfinite(x)&np.isfinite(y)
    if mask.sum()<3:return None
    v=rankdata(x[mask]);w=rankdata(y[mask])
    if not v.std()or not w.std():return 0.
    return float(np.corrcoef(v,w)[0,1])


def summarize(actual,predicted,apps,limits=None):
    seen=np.isfinite(actual)&np.isfinite(predicted)
    v=actual[seen];w=predicted[seen];a=np.asarray(apps)[seen]
    require(len(v)>2,"No numeric observations")
    p,q=np.triu_indices(len(v),1)
    votes=np.sign(v[p]-v[q])
    tied=votes==0
    guesses=np.sign(w[p]-w[q])
    results=(votes*guesses+1.)/2.
    within=(~tied)&(a[p]==a[q])
    out=dict(n=len(v),apps=len(set(a)),rank=rank(v,w),error=float(np.abs(v-w).mean()),
          pairs=int((~tied).sum()),accuracy=float(results[~tied].mean())if (~tied).any()else None,
          within=int(within.sum()),same_app=float(results[within].mean())if within.any()else None)
    if limits is not None:out["interval"]=float((np.abs(v-w)<=limits).mean())
    return out


def describe(truth,answers,apps,interval=None):
    return {col:summarize(y,p,apps,interval[i]if interval is not None else None)
                for i,(col,y,p)in enumerate(zip(COLUMNS,truth.T,answers.T,strict=True))}


def observations(split,commit=None):
    data=grades(split,commit)
    matrices=[np.asarray(rows,dtype="d")for rows in data]
    goal=np.stack([np.nanmean(q,axis=0)for q in matrices])
    apps=[t["app"]for t in ids(split)]
    missing=np.isnan(np.concatenate(matrices)).sum(0).tolist()
    return goal,apps,matrices,missing


def pin():
    return dict(code=sha(__file__),presentation=sha(gauge.__file__),grade=sha(screens.__file__),
           sensors=sight.stamp(),measurements=sha(OUT/"perception.json"),input=sha(OUT/"input.json"))


def fit():
    train=signals("fit")
    observations_=signals("development")
    targets,train_apps,t0,m0=observations("fit")
    truth,apps,t1,m1=observations("development")
    require(np.isfinite(targets).all()and not set(apps)&set(train_apps),"Conflicting data")
    sizes=(.01,.04,.16,.64,2.56,10.24,40.96)
    models={}
    results={}
    for label,fields in OPTIONS.items():
        tries={}
        scores=[]
        for d in gauge.path(train,fields,targets,sizes,BOUNDS):
            values=gauge.estimate(observations_,d)
            y=truth[:,0]
            x=values[:,0]
            merit=rank(y,x)
            err=np.nanmean(np.abs(y-x))
            strength=float(d["strength"])
            scores.append((merit,-err,-strength))
            tries[strength]=(d,values)
        amount=-max(scores)[-1]
        d,prediction=tries[amount]
        spread=np.nanquantile(np.abs(truth-prediction),.9,axis=0,method="higher")
        filename=LOCAL/"fitted"/(label+".npz")
        if not filename.exists():
            pack(filename,**d,fields=np.asarray(COLUMNS),spread=spread)
        with np.load(filename,allow_pickle=False)as reader:
            model={k:reader[k]for k in reader.files}
            require(np.allclose(gauge.estimate(observations_,model),prediction,rtol=0,atol=1.e-10)
                      and np.array_equal(spread,model["spread"]),"Prior model diverged")
        models[label]=sha(filename)
        results[label]=dict(development=describe(truth,prediction,apps),search=scores,regularizer=amount,
                            uncertainty=spread.tolist(),inputs=fields)
        print(label,amount,round(max(scores)[0],4),round(-max(scores)[1],4),flush=True)
    order=sorted(results,key=lambda k:(-results[k]["development"][COLUMNS[0]]["rank"],
                                    results[k]["development"][COLUMNS[0]]["error"],k))
    candidate=next(k for k in order if k in CANDIDATES)
    ordinary=next(k for k in order if k not in CANDIDATES)
    body=dict(framework=pin(),references=models,results=results,challenger=candidate,comparison=ordinary,
              mean=targets.mean(0).tolist(),missing=[m0,m1],train=len(targets),development=len(truth))
    print(candidate,ordinary,seal(OUT/"models.json",body))


def predict():
    info=read(OUT/"models.json")
    require(pin()==info["framework"],"Different training boundary")
    x=signals("held")
    y={"mean":np.repeat([info["mean"]],len(x["common"]),axis=0).tolist()}
    for name,h in info["references"].items():
        path=LOCAL/"fitted"/(name+".npz")
        require(h==sha(path),"Another predictor")
        with np.load(path,allow_pickle=False)as data:
            y[name]=gauge.estimate(x,{k:data[k]for k in data.files}).tolist()
    print(seal(OUT/"committed.json",dict(code=pin(),models=sha(OUT/"models.json"),
                    predictions=seal(LOCAL/"held-predictions.json",y))),flush=True)

def grade():
    evidence=read(OUT/"committed.json")
    trained=read(OUT/"models.json")
    require(pin()==evidence["code"]==trained["framework"]and evidence["models"]==sha(OUT/"models.json")
        and evidence["predictions"]==sha(LOCAL/"held-predictions.json"),"Changed choices")
    token=sha(OUT/"committed.json")
    answers={k:np.asarray(v)for k,v in read(LOCAL/"held-predictions.json").items()}
    truth,apps,matrices,missing=observations("held",token)
    stats={}
    for k,data in answers.items():
        spread=trained["results"].get(k,{}).get("uncertainty")
        stats[k]=describe(truth,data,apps,spread)
        main=stats[k][COLUMNS[0]]
        print(k,main["rank"],main["error"],main["accuracy"],main.get("interval"),flush=True)
    mask=np.array([len(rows)>1 for rows in matrices])
    first=np.stack([m[0]for m in matrices if len(m)>1])
    other=np.stack([np.nanmean(m[1:],0)for m in matrices if len(m)>1])
    people=describe(other,first,np.asarray(apps)[mask])
    chosen=trained["challenger"]
    baseline=trained["comparison"]
    order=sorted(set(apps))
    positions=[np.flatnonzero(np.asarray(apps)==label)for label in order]
    rng=np.random.default_rng(8155)
    y=truth[:,0]
    x=answers[chosen][:,0];ref=answers[baseline][:,0]
    def delta(j):
        return rank(y[j],x[j])-rank(y[j],ref[j]),np.nanmean(np.abs(y[j]-ref[j])-np.abs(y[j]-x[j]))
    changes=delta(np.arange(len(y)))
    paired=[]
    for _ in range(4000):
        indices=np.concatenate([positions[j]for j in rng.integers(len(order),size=len(order))])
        paired.append(delta(indices))
    bounds=np.quantile(paired,[.025,.975],axis=0).T.tolist()
    success=bool(changes[1]>0 and bounds[0][0]>0)
    info=dict(result=stats,ratings=sum(len(q)for q in matrices),missing=missing,assignments=Counter(map(len,matrices)),
           average_first_to_remaining=people,candidate=chosen,comparison=baseline,committed=token,transfer=success,
           delta_rank=float(changes[0]),reduction_error=float(changes[1]),interval=bounds,
           population="Former mobile apps, separate groups. A rough rating supplies no evidence of use or taste.")
    print("first_to_others",people[COLUMNS[0]],chosen,baseline,success,bounds,flush=True)
    print(seal(OUT/"results.json",info))


if __name__=="__main__":
    if sys.argv[1]=="fit":fit()
    if sys.argv[1]=="predict":predict()
    if sys.argv[1]=="grade":grade()
