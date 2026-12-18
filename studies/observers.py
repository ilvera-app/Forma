"""Train only on earlier people and items. Calibrate personal evidence on development people."""
from __future__ import annotations

from collections import Counter,defaultdict
import time,sys,math
import numpy as np
from scipy.linalg import solve,eigh

from .views import get,DIR
from forma.taste_data import ratings,literary,comparisons,source
from forma.perception import Population
from forma.taste import style_input
from forma.mind import sigmoid,pack,normalized
from forma.joint import Joint
from forma.paths import MODELS,HOME,read,sha,key,require,save

MIX={"visual":[.27,.20,.18,.13,.12,.10],"code":[.40,.23,.17,.20],"writing":[.38,.42,.20]}


def represent(raw,train,domain):
    result={}
    parts=[]
    scales=[]
    require(len(raw)==len(MIX[domain]),"Stimulus mismatch")
    for j,(r,part) in enumerate(zip(raw,MIX[domain])):
        x=np.asarray(r,dtype="d")
        mean=x[train].mean(0)
        inverse=(1/np.maximum(x[train].std(0),.035) if (j==0 and domain!="visual") else np.ones(x.shape[1]))
        z=(x-mean)*inverse
        scale=math.sqrt(part/max(.0001,np.mean(np.sum(z[train]**2,axis=1))))
        result[f"mean{j}"]=mean.astype("f")
        result[f"inverse{j}"]=inverse.astype("f")
        scales.append(scale)
        parts.append(z*scale)
    result["scales"]=np.asarray(scales,dtype="f")
    return result,np.hstack(parts)


def material(domain):
    source()
    if domain=="writing":
        styles,training,development,_,info,_=literary()
        take=sorted(set(r[0]for r in training))
        y=np.zeros((len(take),len(styles)))
        for who,i,j,y0 in training:
            y[take.index(who),i]=2.+y0
            y[take.index(who),j]=2.-y0
        train=np.flatnonzero((y>0).any(0))
        values=y[:,train]
        groups=defaultdict(list)
        for t in development:
            groups[t[0]].append(t)
        context=[]
        queries=[]
        for r in groups.values():
            context+=r[:8]
            queries+=r[8:]
        info.update(training_people=key(take))
    else:
        styles,y,language,group,side,(a,b,c),info=ratings(domain)
        train=np.flatnonzero(side==0)
        values=y[np.ix_(a,train)].astype("d")/(2. if domain=="visual"else 1.)
        rng=np.random.default_rng(413)
        sequence=rng.permutation(max(group)+1)[group]%2
        context=list(comparisons(y,language,group,(side==0)&(sequence==0),b,8,734))
        queries=list(comparisons(y,language,group,(side==0)&(sequence==1),b,12,671))
        info.update(training_people=key(a.tolist()))
    require(not set(v for _,i,j,y in context for v in (i,j))&set(v for _,i,j,y in queries for v in (i,j)),
            "No calibration on observed answers")
    return styles,values,train,context,queries,info


def centre(y,valid):
    return valid*(y-(valid*y).sum(1,keepdims=True)/np.maximum(valid.sum(1,keepdims=True),1))


def components(x,values):
    mask=(values>0).astype("d")
    y=centre(values,mask)
    average=y.sum(0)/mask.sum(0).clip(min=1)
    K=x@x.T
    penalty=.38 if values.shape[0]>100 else 1.2
    if len(K)<=x.shape[1]:
        primary=x.T@solve(K+penalty*np.eye(len(K)),average,assume_a="pos")
        d,v=eigh(K,subset_by_index=[max(len(x)-36,0),len(x)-1])
        ids=np.flatnonzero(d>1.e-5)
        projection=x.T@v[:,ids]/np.sqrt(d[ids])
    else:
        gram=x.T@x
        primary=solve(gram+penalty*np.eye(len(gram)),x.T@average,assume_a="pos")
        d,v=eigh(gram,subset_by_index=[max(0,len(gram)-36),len(gram)-1])
        projection=v[:,d>1.e-5]
    scores=x@primary
    seen=x@projection
    return mask,primary,scores,projection,seen


def likelihood_index(vectors,first,pairs,memory,temperature):
    targets=np.asarray(pairs,dtype=int)
    who,left,right,sign=targets.T
    gaps=vectors[left]-vectors[right]
    p=sigmoid(gaps/temperature)
    answer=(sign+1)/2.
    return who,answer,p


def evaluate(styles,features,prior,context,queries,domain):
    view=Joint()
    held=[q for q in queries if q[-1]]
    require(held and context,"No comparison history")
    # Keep one observation per pair and a distribution for its actual observer.
    guesses={}
    for owner,i,j,y in held:
        if (i,j)not in guesses:
            z=view.read("prefer",style_input(domain,styles[[i,j]])).logits
            guesses[i,j]=float(sigmoid((z[0]-z[1])/2.))
    joint=np.asarray([guesses[a,b]for _,a,b,y in held])
    n=max(q[0]for q in context+held)+1
    stats=[]
    for temp in [.15,.3,.6,1.2,2.4]:
        people,_,prob=likelihood_index(features,None,context,None,temp)
        response=np.stack((prob**2,(1.-prob)**2,2.*prob*(1.-prob)),axis=-1)
        pick=np.array([{1:0,-1:1,0:2}[z[-1]] for z in context])
        observed=np.take_along_axis(response,pick[:,None,None],axis=2)[:,:,0]
        owners,answer,p=likelihood_index(features,None,held,None,temp)
        for strength in [0.,.04,.12,.30,.70]:
            mass=np.tile(prior,(n,1))
            for ix,j in enumerate(people):
                a=mass[j]*observed[ix].clip(1.e-6)**strength
                mass[j]=.96*a/a.sum()+.04*mass[j]
                mass[j]=mass[j].clip(1.e-11)
                mass[j]/=mass[j].sum()
            estimate=np.sum(mass[owners]*p,1)
            for share in (.04,.12,.25):
                pred=estimate*(1.-share)+share*joint
                correct=np.where(abs(pred-.5)<1.e-7,.5,(pred>.5)==(answer>.5))
                stats.append(dict(error=float(np.mean((pred-answer)**2)),agreement=float(correct.mean()),
                                  temperature=temp,shared=share,reliability=strength))
    best=min(stats,key=lambda k:(k["error"],-k["agreement"]))
    return best,len(held)


def train(domain):
    from time import monotonic
    start=monotonic()
    styles,values,train,history,test,info=material(domain)
    from perspectives import specialize
    earlier=get(domain)
    parameters,inputs=represent(earlier,train,domain)
    mask,primary,pred,projection,seen=components(inputs[train],values)
    for count in (1,12,50):
        if count==1:
            coef=primary[:,None]
            mass=np.ones(1)
        else:
            adjustment,mass=specialize(mask,values,seen,pred,count,3194+count)
            coef=primary[:,None]+projection@adjustment.T
        matrix=inputs@coef
        verify,size=evaluate(styles,matrix,mass,history,test,domain)
        name=MODELS/f"observers-{domain}-{count}.npz"
        pack(name,**parameters,coefficients=coef.astype("f"),domain=domain,prior=mass,
             bias=np.zeros(count,dtype="f"),temperature=verify["temperature"],shared=verify["shared"],
             reliability=verify["reliability"])
        check=Population(domain,count).coordinates(earlier)
        diff=float(np.abs(matrix-check).max())
        require(diff<.001,"Perception export discrepancy")
        save(name.with_suffix(".json"),dict(name=domain,views=count,training=info,inputs=sha(DIR/f"{domain}.npz"),
                training_subjects=values.shape[0],items=len(train),indices=key(train.tolist()),
                observations=int(mask.sum()),calibration=verify,development_pairs=size,weights=sha(name),
                margin=diff,prior=sha(__file__),engine=sha(HOME/"forma/perception.py")))
        print(domain,count,verify,size,round(monotonic()-start,1),flush=True)


if __name__=="__main__":
    import math
    for group in sys.argv[1:]:
        train(group)
