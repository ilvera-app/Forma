"""Post-selection diagnostic. Hold the candidate pool fixed and compare rerankers."""
from studies.horizon_catalog import *
from forma.horizon_catalog import features
from sklearn.linear_model import LogisticRegression


def fit_prior():
    v=load_corpus("validation")
    emb,m=embedding_mode(WEIGHTS,v)
    ids=np.setdiff1d(np.arange(len(v["text"])),subset(v["text"],1536,178).numpy())
    perm=np.random.default_rng(568).permutation(ids)
    bank=Catalog(v["code"][perm],emb[1][perm],m.frequency.numpy())
    rows=[]
    y=[]
    for j,k in enumerate(perm[:6000]):
        e=bank.probe(v["text"][k],emb[0][k],(0,3,14)[j%3])
        x=features(e)
        chosen=np.unique(np.concatenate([np.argsort(-x[:,i],kind="stable")[:14]for i in (0,1)]+
                                         [np.flatnonzero(e.ids==j)]))
        rows.append(x[chosen][:,[0,2,3,4,5,8,9]])
        y.append(e.ids[chosen]==j)
    lr=LogisticRegression(C=2.,max_iter=400,random_state=522).fit(np.concatenate(rows),np.concatenate(y))
    return lr.coef_[0]


def run_audit():
    ready()
    torch.set_num_threads(1)
    w=fit_prior()
    coeff=np.array(read(RESULT/"calibration.json")["coeff"])
    x=load_corpus("test")
    vectors,m=embedding_mode(WEIGHTS,x)
    perm=np.random.default_rng(74207).permutation(len(x["text"]))
    bank=Catalog(x["code"][perm],vectors[1][perm],m.frequency.numpy())
    rows=[]
    scores={"dense":[],"prior":[],"fixed":[]}
    start=time.perf_counter()
    for i,(query,vec)in enumerate(zip(x["text"],vectors[0])):
        e=bank.probe(query,vec,14)
        rows.append(len(e.ids))
        a=features(e)
        for tag,z in (("fixed",a@coeff[:-1]),("prior",a[:,[0,2,3,4,5,8,9]]@w),("dense",a[:,1])):
            order=np.argsort(-z,kind="stable")[:10]
            scores[tag].append((perm[e.ids[order]].tolist()+[-1]*10)[:10])
    elapsed=time.perf_counter()-start
    path=STORE/"catalog-audit.npz"
    with path.open("xb")as f:np.savez(f,**scores)
    targets=np.arange(len(rows))
    results={k:metrics(np.array(v),targets)for k,v in scores.items()}
    active=read(STORE/"catalog.json")
    matches=sum(r["stage"]==2 and r["ranking"]==s for r,s in zip(active,scores["fixed"]))
    require(matches==sum(r["stage"]==2 for r in active),"Inconsistent index reproduction")
    timing=dict(mean=float(np.mean(rows)),seconds=elapsed)
    counts={}
    for i,(record,fixed)in enumerate(zip(active,scores["fixed"])):
        c=counts.setdefault(str(record["stage"]),Counter())
        c["n"]+=1
        c["adaptive_top1"]+=int(record["ranking"][0]==i)
        c["fixed_top1"]+=int(fixed[0]==i)
        c["adaptive_top10"]+=int(i in record["ranking"])
        c["fixed_top10"]+=int(i in fixed)
    seal(RESULT/"supplement-catalog.json",dict(source=sha(__file__),posthoc=True,stages=counts,
          metrics=results,timing=timing,prior=w.tolist(),digest=sha(path)))
    print(results,counts,timing)


if __name__=="__main__":run_audit()
