"""Frozen post-training evaluation and summed diagnostic scores. Fresh processes load explicit checkpoints."""
import time,os,json,sys,tempfile,random,subprocess
from collections import Counter
import numpy as np
from forma.paths import *
from .horizon_sources import OUT,ROOT
from .horizon_fitdata import DATA,MODEL
from .horizon_long import PROGRESS

RUN="five-hours"
RESULT=OUT/"evaluation"
STORE=ROOT/"evaluation"
WEIGHTS=MODEL/RUN/"best.npz"


def implementation():
    paths=list((HOME/"forma").glob("*.py"))+list((HOME/"studies").glob("horizon*.py"))
    return {str(p.relative_to(HOME).as_posix()):sha(p)for p in paths}


def lock():
    report=read(PROGRESS/RUN/"complete.json")
    require(report["steps"]>0 and report["wall"]>=18000 and report["sha"]==sha(WEIGHTS),"Training incomplete")
    from .horizon_freeze import references
    from .horizon_long import pins
    plan=read(OUT/"review-plan.json")
    require(plan["source"]==implementation(),"Implementation changed after freeze")
    require(plan["inputs"]==references(),"Data changed after freeze")
    train_plan=read(PROGRESS/RUN/"plan.json")
    require(train_plan["pins"]==pins() and all(plan[k]==train_plan[k]for k in ("seconds","threads","interval")),"Training changed")
    meta=read(PROGRESS/RUN/"metrics.json")
    best=max(meta["records"],key=lambda r:r["metrics"]["score"])
    require(best["file"]==report["chosen"]and best["sha"]==report["sha"],"Invalid checkpoint selection")
    require(all(r["sha"]==sha(MODEL/RUN/r["file"])for r in meta["records"]),"Changed checkpoint")
    meta=dict(plan=sha(OUT/"review-plan.json"),trained=report["sha"],complete=sha(PROGRESS/RUN/"complete.json"),
              selection="highest prespecified validation score",initial=sha(MODEL/RUN/"checkpoint-00000000.npz"))
    seal(RESULT/"lock.json",meta)


def ready():
    pin=read(RESULT/"lock.json")
    require(pin["trained"]==sha(WEIGHTS)and pin["plan"]==sha(OUT/"review-plan.json"),"Changed candidate")


def lexical(x,freq):
    from scipy.sparse import csr_matrix
    i,j=np.nonzero(x)
    w=x[i,j]
    m=csr_matrix((freq[w]**2,(i,w)),shape=(len(x),len(freq)),dtype=np.float32)
    return m.multiply(1/np.sqrt(np.maximum(np.asarray(m.power(2).sum(axis=1)),1e-10))).tocsr()


def embedding_mode(ckpt,x):
    import torch
    from forma.horizon_model import load_weights
    model=load_weights(ckpt)
    with torch.inference_mode():
        vectors=[]
        for k in ("text","code"):
            batch=torch.from_numpy(x[k].astype("int32"))
            vectors.append(torch.cat([model.embed(t,k=="text")for t in batch.split(512)]).numpy())
        return vectors,model


def masked(model,x):
    import torch
    logits=[]
    with torch.inference_mode():
        for j in range(0,len(x["site"]),512):
            sel=slice(j,j+512)
            z=torch.from_numpy(x["site"][sel].astype("int32"))
            t=torch.from_numpy(x["text"][x["owner"][sel]].astype("int32"))
            logits.append(model.sites(z,t).numpy())
    return np.concatenate(logits)


def top(scores,n=10):
    require(np.isfinite(scores).all(),"Bad similarity")
    ids=np.argpartition(-scores,n-1,axis=1)[:,:n]
    return np.take_along_axis(ids,np.argsort(-np.take_along_axis(scores,ids,axis=1),axis=1,kind="stable"),axis=1)


def metrics(ids,label):
    hit=ids==np.asarray(label)[:,None]
    return dict(n=len(label),top1=int(hit[:,0].sum()),top5=int(hit[:,:5].sum()),top10=int(hit.sum()),
                mrr10=float((hit/(1+np.arange(ids.shape[1]))).sum(1).mean()))


def semantic():
    import torch
    from .horizon_fitdata import load_corpus
    from forma.horizon_sense import LABELS,LABEL_FAMILY
    ready()
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    start=time.perf_counter()
    x=load_corpus("test")
    train=load_corpus("train")
    vectors,m=embedding_mode(WEIGHTS,x)
    initial,untrained=embedding_mode(MODEL/RUN/"checkpoint-00000000.npz",x)
    freq=m.frequency.numpy()
    docs=lexical(x["code"],freq).T
    queries=lexical(x["text"],freq)
    records={k:[] for k in ("lexical","initial","trained","fusion")}
    for j in range(0,len(x["text"]),128):
        p=slice(j,j+128)
        prior=(queries[p]@docs).toarray()
        current=vectors[0][p]@vectors[1].T
        values=dict(lexical=prior,initial=initial[0][p]@initial[1].T,trained=current,fusion=current+.45*prior)
        for k,v in values.items():records[k].append(top(v))
    predictions={"search_"+k:np.concatenate(v)for k,v in records.items()}
    y=x["label"].astype("int64")
    global_scores=np.bincount(train["label"],minlength=len(LABELS))
    majority=np.broadcast_to(global_scores,(len(y),len(LABELS))).copy().astype("f")
    site_y=m.family[y].numpy()
    scramble=dict(x,text=np.roll(x["text"],1,axis=0))
    empty=dict(x,text=np.zeros_like(x["text"]))
    for arm,a in (("frequency",majority),("initial",masked(untrained,x)),("trained",masked(m,x)),
                  ("wrong_brief",masked(m,scramble)),("no_brief",masked(m,empty))):
        # The syntax family is given. Alternatives from other families are not eligible.
        a[~site_y]=-1e8
        ids=top(a)
        ids[~np.take_along_axis(site_y,ids,axis=1)]=-1
        predictions["site_"+arm]=ids
    STORE.mkdir(exist_ok=True,parents=True)
    file=STORE/"semantic.npz"
    with file.open("xb")as f:np.savez(f,**predictions)
    metrics0={k:metrics(v,y if k.startswith("site")else np.arange(len(x["text"]))) for k,v in predictions.items()}
    by_kind={}
    for k,idx in LABEL_FAMILY.items():
        subset=np.isin(y,idx)
        by_kind[k]={a:metrics(v[subset],y[subset]) for a,v in predictions.items() if a.startswith("site")}
    # Stratify after locking by token hashes shared with the paired code.
    overlaps=np.array([len((set(a)&set(b))-{0})for a,b in zip(x["text"],x["code"])])
    strata={}
    for name,subset in [("none",overlaps==0),("one",overlaps==1),("more",overlaps>=2)]:
        if np.any(subset):
            strata[name]={a:metrics(v[subset],np.flatnonzero(subset)) for a,v in predictions.items() if a.startswith("search")}
    seal(RESULT/"semantic.json",dict(arms=metrics0,kinds=by_kind,overlap=strata,predictions=sha(file),
           seconds=time.perf_counter()-start,source=read(OUT/"data.json")["corpus"]["test"]))
    print(metrics0,flush=True)


if __name__=="__main__":
    if sys.argv[1]=="lock":lock()
    elif sys.argv[1]=="semantic":semantic()
