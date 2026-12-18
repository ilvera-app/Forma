"""Training and parity checks for the entire learned view. NumPy-only inference."""
from __future__ import annotations

from collections import Counter
import math
from pathlib import Path
import time
import numpy as np

from .joint import Joint,QUESTIONS,LOCAL,CROSS,UNIT,translated
from .learn import flatten
from .mind import WIDTH,DEPTH
from .paths import require,sha,read,key,digest,save


def documents(lessons):
    xx,yy,offsets=flatten(lessons)
    mean=xx.mean(0,dtype="d").astype("f")
    inverse=1/np.maximum(xx.std(0,dtype="d").astype("f"),.10)
    xx-=mean
    xx*=inverse
    np.clip(xx,-6.,6.,out=xx)
    weight=np.array([v.scale for v in lessons],dtype="d")
    weight/=weight.sum()
    return dict(x=xx,y=yy,offset=offsets,size=np.diff(offsets),mean=mean,inverse=inverse,weight=weight)


def schedules(banks,rounds,batch,seed):
    """Same ordered examples in every experiment, including the disjoint control."""
    rng=np.random.default_rng(seed)
    agenda=[]
    for start in range(0,rounds,8):
        passes=min(rounds-start,8)
        draws={}
        for q in QUESTIONS:
            bank=banks[q]
            n=len(bank["size"])
            ids=rng.choice(n,size=passes*batch,replace=True,p=bank["weight"])
            order=np.argsort(bank["size"][ids]+rng.random(len(ids))*3)
            draws[q]=ids[order].reshape(passes,batch)[rng.permutation(passes)]
        for t in range(passes):
            agenda.extend((str(q),draws[q][t])for q in rng.permutation(QUESTIONS))
    return agenda


def train(corpus,mode="shared",seed=1461,rounds=256,batch=24,rate=.0028,log=None,
          initial=None,weights=None):
    started=time.perf_counter()
    import torch
    import torch.nn.functional as F
    torch.set_num_threads(1)
    require(set(corpus)==set(QUESTIONS) and mode in ("shared","separate","alone","coupled"),
            "Missing experience")
    rng=np.random.default_rng(seed)
    torch.manual_seed(seed)
    params={}
    buffers={}
    def initialize(k,shape,gain=1.,shared=None):
        if shared is None:
            v=torch.randn(*shape)*float(gain/math.sqrt(shape[0])) if gain else torch.zeros(*shape)
        else:
            v=shared.detach().clone()
        params[k]=torch.nn.Parameter(v)
        return params[k]

    banks={}
    for q in QUESTIONS:
        banks[q]=documents(corpus[q])
        if weights is not None:
            w=banks[q]["weight"]*np.array(weights[q],dtype=float)
            require(w.shape==banks[q]["weight"].shape and (w>0).all() and np.isfinite(w).all(),"Teacher inputs")
            banks[q]["weight"]=w/w.sum()
        buffers[translated(q)+"mean"]=banks[q]["mean"]
        buffers[translated(q)+"inverse"]=banks[q]["inverse"]
    agenda=schedules(banks,rounds,batch,seed)
    schedule=key([[q,ids.tolist()]for q,ids in agenda])
    D=DEPTH
    for q in QUESTIONS:
        prefix=translated(q)
        initialize(prefix+"sensory",(WIDTH,D))
        initialize(prefix+"offset",(D,),1.5)
    shapes=dict(self=(D,D),context=(D,D),average=(D,D),peak=(D,D),relevance=(D,),
                attended=(D,D),shift=(D,),refine=(D,D),final=(D,),answer=(D,),prior=(1,))
    scale=dict(shift=0.,final=0.,prior=0.,refine=.8,answer=.5,relevance=.4)
    for k,shape in shapes.items():
        shared_parameter=initialize("global."+k,shape,scale.get(k,.48))
        if mode=="separate":
            for q in QUESTIONS:
                initialize(translated(q)+k,shape,shared=shared_parameter)
            del params["global."+k]
    if initial is not None:
        require(initial.mode==mode and all(np.array_equal(initial.w[k],v)for k,v in buffers.items()),
                "A new input basis requires its own validation")
        for k,old in list(params.items()):
            require(tuple(old.shape)==initial.w[k].shape,"Changed model")
            params[k]=torch.nn.Parameter(torch.from_numpy(initial.w[k].copy()))
    opt=torch.optim.AdamW(params.values(),lr=rate,weight_decay=.004)
    def forward(q,inputs,mask):
        address=translated(q)
        letter=address if mode=="separate"else "global."
        a={k:params[letter+k]for k in CROSS}
        z=torch.tanh(inputs@params[address+"sensory"]+params[address+"offset"])
        mean=(z*mask[:,:,None]).sum(1,keepdim=True)/mask.sum(1)[:,None,None]
        peak=z.masked_fill(~mask[:,:,None],-torch.inf).amax(1,keepdim=True)
        weights=(z@a["relevance"]).masked_fill(~mask,-1.e6).softmax(1)
        pooled=weights[:,None]@z
        if mode=="alone":
            mean=mean*0
            peak=peak*0
            pooled=pooled*0
        base=z@a["self"]+(z*mean)@a["context"]
        combined=mean@a["average"]+peak@a["peak"]+pooled@a["attended"]
        y=torch.tanh(base+combined+a["shift"])+z
        latent=torch.tanh(y@a["refine"]+a["final"])
        logits=latent@a["answer"]+a["prior"]
        return logits
    by_kind={q:[]for q in QUESTIONS}
    logbook=[]
    for j,(q,ids)in enumerate(agenda):
        if j==int(len(agenda)*.77):
            opt.param_groups[0]["lr"]*=.28
        bank=banks[q]
        sizes=bank["size"][ids]
        width=int(sizes.max())
        mask0=np.arange(width)[None,:]<sizes[:,None]
        index=np.where(mask0,bank["offset"][ids,None]+np.arange(width),0)
        mask=torch.from_numpy(mask0)
        target=torch.from_numpy(bank["y"][index])*mask
        x=torch.from_numpy(bank["x"][index])
        score=forward(q,x,mask)
        prob=score.masked_fill(~mask,-1.e6).log_softmax(1)
        count=target.sum(1)
        selective=(count>0)&(count<mask.sum(1))
        ranking=-(prob*target).sum(1)/count.clamp(min=1)*selective
        independent=F.binary_cross_entropy_with_logits(score,target,reduction="none")
        event=(independent*mask).sum(1)/mask.sum(1)
        # One likelihood of observed events and one objective for choosing among them.
        loss=(event+.55*ranking).mean()
        opt.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(list(params.values()),2.,error_if_nonfinite=True)
        opt.step()
        by_kind[q].append(float(loss.detach()))
        if (j+1)%(len(agenda)//4)==0:
            metric=dict(step=j+1,loss=round(float(np.mean([np.mean(v[-40:])for v in by_kind.values()])),5),
                        seconds=round(time.perf_counter()-started,2))
            logbook.append(metric)
            if log:log(metric)
    w=dict(version=np.array(UNIT),mode=np.array(mode),questions=np.array(QUESTIONS),**buffers)
    w.update({k:v.detach().numpy().copy()for k,v in params.items()})
    model=Joint(weights=w)
    errors={}
    with torch.inference_mode():
        for q in QUESTIONS:
            collection=corpus[q]
            i=int(rng.integers(len(collection)))
            row=collection[i]
            offset=banks[q]["offset"][i]
            x=torch.from_numpy(banks[q]["x"][None,offset:offset+row.size])
            actual=forward(q,x,torch.ones((1,row.size),dtype=torch.bool))[0].numpy()
            new=model.read(q,row.x)
            errors[q]=float(np.max(np.abs(actual-new.logits)))
    require(max(errors.values())<.0002,"Training and runtime differ")
    meta=dict(mode=mode,seed=seed,rounds=rounds,batch=batch,schedule=schedule,updates=len(agenda),loss=logbook,
              parameters=sum(v.numel()for v in params.values()),counts={k:len(v)for k,v in corpus.items()},
              alternatives=sum(len(d["x"])for d in banks.values()),delta=errors,
              seconds=round(time.perf_counter()-started,3))
    return model,meta
