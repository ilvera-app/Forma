"""Post-training calibration uses only development pairs outside the checkpoint retrieval subset."""
from .horizon_assess import *
from .horizon_fitdata import load_corpus
from .horizon_long import subset
from forma.horizon_catalog import Catalog,fit,search
import torch


def calibrate(weights,limit=6000):
    v=load_corpus("validation")
    emb,m=embedding_mode(weights,v)
    ids=np.setdiff1d(np.arange(len(v["text"])),subset(v["text"],1536,178).numpy())
    # No test index or labels in ranker training.
    perm=np.random.default_rng(568).permutation(ids)
    bank=Catalog(v["code"][perm],emb[1][perm],m.frequency.numpy())
    coeff=fit(bank,v["text"][perm[:limit]],emb[0][perm[:limit]],np.arange(limit))
    return dict(n=limit,pool=len(perm),ids=key(perm[:limit].tolist()),model=sha(weights),coeff=coeff.tolist())


def run():
    ready()
    torch.set_num_threads(1)
    p=RESULT/"calibration.json"
    if not p.exists():seal(p,calibrate(WEIGHTS))
    calibration=read(p)
    require(calibration["model"]==sha(WEIGHTS),"Wrong calibration")
    weights=np.array(calibration["coeff"])
    start=time.perf_counter()
    x=load_corpus("test")
    vectors,m=embedding_mode(WEIGHTS,x)
    perm=np.random.default_rng(74207).permutation(len(x["text"]))
    bank=Catalog(x["code"][perm],vectors[1][perm],m.frequency.numpy())
    seconds=time.perf_counter()-start
    result=[]
    for i,(query,vec)in enumerate(zip(x["text"],vectors[0])):
        start=time.perf_counter_ns()
        r=search(bank,query,vec,weights)
        r["ns"]=time.perf_counter_ns()-start
        for k in ("ranking","initial"):r[k]=perm[r[k]].tolist()
        result.append(r)
        if i%5000==0:print("queries",i,flush=True)
    file=STORE/"catalog.json"
    digest=seal(file,result)
    report=dict(construction_s=seconds,n=len(result),frozen=digest,coeff=sha(p),stage=Counter(str(r["stage"])for r in result))
    for k in ("unique","comparisons","ns"):
        a=[r[k]for r in result]
        report[k]=dict(mean=float(np.mean(a)),p50=float(np.median(a)),p95=float(np.percentile(a,95)),maximum=max(a))
    for k in ("ranking","initial"):
        padded=np.array([(r[k]+[-1]*10)[:10]for r in result])
        report[k]=metrics(padded,np.arange(len(result)))
    seal(RESULT/"catalog.json",report)
    print(report)


if __name__=="__main__":run()
