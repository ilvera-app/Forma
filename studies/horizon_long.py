"""Wall-budgeted local joint learning. No final test data enters this process."""
from pathlib import Path
import time,os,json,math,sys,datetime as dt,random,io
import numpy as np
import torch
from torch.nn import functional as F
from forma.horizon_model import Horizon,save_weights,load_weights
from forma.horizon_features import OPS
from forma.paths import *
from .horizon_fitdata import MODEL,ROOT,OUT,load_corpus,load_paths,load_behavior

PROGRESS=OUT/"training"
SEED=2180647


def utc():return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def pins():
    paths=["forma/horizon_model.py","forma/horizon_sense.py","forma/horizon_features.py",
           "studies/horizon_long.py","studies/horizon_bridge.py","results/horizon/bridge.json","studies/horizon_fitdata.py","studies/horizon_teacher.py",
           "results/horizon/data.json","results/horizon/teaching.json","results/horizon/paths.json"]
    return {p:sha(HOME/p)for p in paths}


def tensor(data):
    return {k:torch.from_numpy(a.astype("int32") if a.dtype==np.uint16 else a) for k,a in data.items()}


def split(data):
    # For multidomain records, reserve entire teacher families and entire issues.
    ids=data["group"]
    return np.flatnonzero(ids%10!=0),np.flatnonzero(ids%10==0)


def subset(x,k,seed):
    return torch.as_tensor(np.random.default_rng(seed).choice(len(x),min(len(x),k),replace=False))


def batches(model,data,x,text):
    return torch.cat([model.embed(t,text)for t in data[x].split(512)])


def order_accuracy(scores,k=1):
    y=torch.arange(len(scores))
    return float((scores.topk(k,dim=1).indices==y[:,None]).any(dim=1).float().mean())


@torch.inference_mode()
def validate(m,valid,paths,behavior,path_ids,b_ids):
    m.eval()
    ids=subset(valid["text"],1536,178)
    text=batches(m,valid["text"],ids,True)
    code=batches(m,valid["code"],ids,False)
    scores=text@code.T
    result=dict(search_1=order_accuracy(scores),search_10=order_accuracy(scores,10))
    idx=subset(valid["label"],4096,179)
    y=valid["label"][idx].long()
    contexts=valid["site"][idx]
    hints=valid["text"][valid["owner"][idx].long()]
    logits=torch.cat([m.sites(x,t)for x,t in zip(contexts.split(512),hints.split(512))])
    logits.masked_fill_(~m.family[y],-1e4)
    result["site_1"]=float((logits.argmax(1)==y).float().mean())
    result["site_4"]=float((logits.topk(4,dim=1).indices==y[:,None]).any(1).float().mean())
    z=torch.as_tensor(path_ids[:768])
    p=batches(m,paths["text"],z,True)@batches(m,paths["code"],z,False).T
    # More than one issue can refer to an identical file.
    gold=paths["code"][z]
    result["path_5"]=float((gold[p.topk(5,dim=1).indices]==gold[:,None,:]).all(-1).any(1).float().mean())
    y=behavior["verdict"][b_ids].float()
    signal=m.relation(behavior["x"][behavior["owner"][b_ids].long()])
    s=m.survival(signal,behavior["features"][b_ids]).sigmoid()
    result["candidate_brier"]=float(((y-s)**2).mean())
    result["candidate_acc"]=float(((s>=.5)==y.bool()).float().mean())
    # Predeclared score favors downstream performance. Ties keep the earlier weights.
    result["score"]=.28*result["search_10"]+.12*result["search_1"]+.25*result["site_1"]+.10*result["site_4"]+.10*result["path_5"]+.15*(1-result["candidate_brier"])
    m.train()
    return result


def pack_model(m,word,dense,step,rng,elapsed,path,hard,meta):
    state=dict(weights=m.state_dict(),word=word.state_dict(),dense=dense.state_dict(),step=step,
               rng=json.dumps(rng.bit_generator.state),torch_rng=torch.get_rng_state(),
               elapsed=elapsed,hard={k:torch.as_tensor(v)for k,v in hard.items()},meta=meta)
    buf=io.BytesIO()
    torch.save(state,buf)
    atomic(path,buf.getvalue())


def phase(p):
    if p<.34:return "alignment"
    if p<.64:return "joint"
    if p<.86:return "counterexamples"
    return "fine_tuning"


def run(seconds,label,threads=3,interval=600):
    torch.set_num_threads(threads)
    torch.set_num_interop_threads(1)
    torch.manual_seed(SEED)
    rng=np.random.default_rng(SEED)
    folder=MODEL/label
    log=PROGRESS/label
    folder.mkdir(exist_ok=True,parents=True)
    spec=dict(pins=pins(),seconds=seconds,threads=threads,seed=SEED,interval=interval,torch=str(torch.__version__))
    seal(log/"plan.json",spec)
    train=tensor(load_corpus("train"))
    valid=tensor(load_corpus("validation"))
    bridge_file=ROOT/"bridges/combined.npz"
    require(sha(bridge_file)==read(OUT/"bridge.json")["file"],"Changed bridge")
    with np.load(bridge_file,allow_pickle=False)as data:
        bridge=tensor(data)
    paths=load_paths()
    path_train,path_hold=split(paths)
    paths=tensor(paths)
    behavior=load_behavior()
    fit,hold=split(behavior)
    accept=np.isin(behavior["owner"],fit)
    b_train=np.flatnonzero(accept)
    b_hold=np.flatnonzero(~accept)
    b_tasks=fit[behavior["label"][fit,0]>=0]
    behavior=tensor(behavior)
    m=Horizon()
    with torch.no_grad():
        x=behavior["x"][fit]
        m.center.copy_(x.mean(0))
        m.spread.copy_(1/x.std(0).clamp(min=.1))
        freq=torch.bincount(train["code"].flatten().long(),minlength=len(m.frequency)).float()
        m.frequency.copy_((1+torch.log((len(train["code"])+1)/(freq+1))).clamp(1,8).sqrt())
        m.frequency[0]=0
    dense_params=[v for name,v in m.named_parameters()if name!="words.weight"]
    sparse=torch.optim.Adagrad([m.words.weight],lr=.04)
    dense=torch.optim.AdamW(dense_params,lr=.001,weight_decay=.025)
    progress=folder/"continuation.pt"
    step=0
    already=0.
    meta=dict(records=[],best=-1,best_step=-1,exposures=dict(pairs=0,sites=0,paths=0,proposals=0,behaviors=0,grounded=0))
    hard={k:np.empty(0,dtype="int64")for k in ("pair","site","judge")}
    if progress.exists():
        r=torch.load(progress,map_location="cpu",weights_only=True)
        m.load_state_dict(r["weights"]);sparse.load_state_dict(r["word"]);dense.load_state_dict(r["dense"])
        step=r["step"];already=r["elapsed"];meta=r["meta"]
        rng.bit_generator.state=json.loads(r["rng"]);torch.set_rng_state(r["torch_rng"])
        hard={k:v.numpy()for k,v in r["hard"].items()}
        del r
    initial=time.perf_counter()
    def elapsed():return already+time.perf_counter()-initial
    last_beat=-20
    last_saved=already
    window=[]
    def record(seconds,label):
        val=validate(m,valid,paths,behavior,path_hold,b_hold)
        require(all(math.isfinite(v)for v in val.values()),"Invalid measurement")
        name=f"checkpoint-{step:08}.npz"
        save_weights(folder/name,m)
        h=sha(folder/name)
        result=dict(utc=utc(),phase=label,step=step,seconds=round(seconds,3),metrics=val,
                    file=name,sha=h,exposures=dict(meta["exposures"]))
        meta["records"].append(result)
        if val["score"]>meta["best"]:
            meta.update(best=val["score"],best_step=step,best_file=name)
            atomic(folder/"best.npz",(folder/name).read_bytes())
        save(log/"metrics.json",meta)
        print(label,step,round(seconds),round(val["score"],4),round(val["search_10"],3),
              round(val["site_1"],3),round(val["candidate_brier"],4),flush=True)
    if step==0:
        record(0,"initial")
        initial=time.perf_counter()
        meta["training_start"]=utc()
    def replay(which,ids,fraction):
        cache=hard[which]
        if len(cache)>40 and fraction>0:
            k=int(len(ids)*fraction)
            ids[:k]=rng.choice(cache,k)
        return torch.as_tensor(ids)
    def remember(which,ids,errors):
        new=ids[errors].detach().numpy()
        if len(new):
            hard[which]=np.concatenate([hard[which],new[-48:]])[-12000:]
    def retrieval(a,b,noise):
        text=m.embed(a,True,noise)
        code=m.embed(b,False,noise)
        scales=m.log_temperature.exp().clamp(3,60)
        scores=scales*text@code.T
        target=torch.arange(len(a))
        loss=.5*(F.cross_entropy(scores,target,label_smoothing=.02)+F.cross_entropy(scores.T,target,label_smoothing=.02))
        return loss,scores.detach().argmax(1)!=target
    last=elapsed()
    while elapsed()<seconds:
        t=elapsed();p=min(1.,t/seconds)
        label_phase=phase(p)
        if t-last_saved>=interval or (last_saved==0 and t>=180):
            record(t,label_phase)
            last_saved=elapsed()
            pack_model(m,sparse,dense,step,rng,last_saved,progress,hard,meta)
        if t-last_beat>=30 or step==0:
            save(log/"progress.json",dict(utc=utc(),wall=elapsed(),goal=seconds,step=step,phase=label_phase,
                 best=meta["best"],loss=float(np.mean(window)) if window else None,
                 exposures=meta["exposures"],last_checkpoint=meta["records"][-1]["file"]))
            last_beat=t
            window=[]
        # Update the dictionary more slowly as supervision shifts to corrected proposals.
        warm=min(1.,(step+1)/100)
        anneal=.12+.88*math.cos(.5*math.pi*p)**2
        sparse.param_groups[0]["lr"]=.037*(.4+.6*anneal)*warm
        dense.param_groups[0]["lr"]=.00085*anneal*warm
        sparse.zero_grad(set_to_none=True);dense.zero_grad(set_to_none=True)
        b=256
        frequency={"alignment":(.57,.34,.06,.03),"joint":(.38,.38,.12,.12),
                   "counterexamples":(.32,.33,.13,.22),"fine_tuning":(.31,.39,.14,.16)}[label_phase]
        task=rng.choice(4,p=frequency)
        if rng.random()<(.045 if p<.34 else .085):task=4
        fraction=.20 if label_phase in ("counterexamples","fine_tuning")else 0.
        noise=.24 if label_phase=="counterexamples" else .18 if label_phase!="fine_tuning"else .085
        counts=meta["exposures"]
        if task==0:
            pool=rng.integers(len(train["text"]),size=b)
            # Present similar functions in the same batch, without task IDs or test labels.
            if p>.12 and rng.random()<.54:
                for start_i in (0,64,128):
                    begin=rng.integers(len(train["text"])-256)
                    pool[start_i:start_i+64]=begin+rng.choice(256,64,replace=False)
            ids=replay("pair",pool,fraction)
            loss,miss=retrieval(train["text"][ids],train["code"][ids],noise)
            remember("pair",ids,miss)
            counts["pairs"]+=b
        elif task==1:
            ids=replay("site",rng.integers(len(train["site"]),size=b),fraction)
            actions=train["label"][ids].long()
            logits=m.sites(train["site"][ids],train["text"][train["owner"][ids].long()],noise*.65)
            logits=logits.masked_fill(~m.family[actions],-1e4)
            loss=F.cross_entropy(logits,actions)
            remember("site",ids,logits.detach().argmax(1)!=actions)
            counts["sites"]+=b
        elif task==2:
            ids=rng.choice(path_train,b,replace=False)
            loss,_=retrieval(paths["text"][ids],paths["code"][ids],noise)
            loss=loss*.65
            counts["paths"]+=b
        elif task==4:
            ids=rng.choice(len(bridge["x"]),128,replace=False)
            target=bridge["index"][ids].long()
            # Align code with its measured effects. Treat observations of the same
            # program as positives, and ignore pairs with indistinguishable effects.
            effect=bridge["x"][ids]
            observed=m.relation(effect+torch.randn_like(effect)*.015)
            query=F.normalize(m.align(observed),dim=-1)
            key0=m.embed(train["code"][target],False,noise)
            scores=18.*query@key0.T
            similar=(target[:,None]==target[None,:])|(torch.cdist(effect,effect)<.005)
            truth=similar.float()/similar.sum(-1,keepdim=True)
            loss=.35*F.cross_entropy(scores,truth)
            counts["grounded"]+=len(ids)
        else:
            ids=rng.choice(b_tasks,b)
            p0=m.plan(m.relation(behavior["x"][ids]))
            y=behavior["label"][ids].float()
            loss=F.binary_cross_entropy_with_logits(p0,y,pos_weight=torch.tensor(5.))
            j=replay("judge",rng.choice(b_train,b),fraction)
            z=m.relation(behavior["x"][behavior["owner"][j].long()])
            s=m.survival(z,behavior["features"][j])
            wants=behavior["verdict"][j].float()
            loss=loss+F.binary_cross_entropy_with_logits(s,wants)
            remember("judge",j,(s.detach()>=0)!=wants.bool())
            counts["proposals"]+=b
            counts["behaviors"]+=b
        require(bool(torch.isfinite(loss)),"Nonfinite loss")
        loss.backward()
        torch.nn.utils.clip_grad_norm_(dense_params,3.,error_if_nonfinite=True)
        dense.step()
        if task!=3:sparse.step()
        step+=1
        window.append(float(loss.detach()))
        # Exclude long suspension from credited training time.
        now=elapsed()
        if now-last>90:initial+=now-last
        last=elapsed()
    record(elapsed(),"final")
    best=folder/meta["best_file"]
    atomic(folder/"best.npz",best.read_bytes())
    summary=dict(utc=utc(),wall=elapsed(),goal=seconds,steps=step,chosen=meta["best_file"],sha=sha(best),
            initial=meta["records"][0]["metrics"],peak=meta["best"],parameters=sum(p.numel()for p in m.parameters()),
            exposures=meta["exposures"],ncheckpoints=len(meta["records"]),plan=sha(log/"plan.json"))
    save(log/"complete.json",summary)
    save(log/"progress.json",dict(summary,phase="complete"))
    print("complete",summary,flush=True)


if __name__=="__main__":
    run(int(sys.argv[1]),sys.argv[2],int(sys.argv[3]),int(sys.argv[4]))
