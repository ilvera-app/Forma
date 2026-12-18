"""Exploratory capacity check. The unprotected nonlinear control is never promoted."""
from evaluation.structural_continue import load,additional
from discovery.structural_growth import *
from sklearn.ensemble import HistGradientBoostingClassifier
from threadpoolctl import threadpool_limits
import time,sys
def model():
    data=[r for r in load("practice","practice")if r["actions"]][:-48]
    data.extend(r for r in load("later","later")if r["actions"])
    hold=load("growth","fresh")
    seen={key(v["source"])for v in data+hold}
    for r in additional():
        k=key(r["source"])
        if k not in seen:
            data.append(r)
            seen.add(k)
    require(len(data)==2126,"size")
    train=list(map(encode,data))
    # No protected outcome or demonstration identity in input features.
    def context(x):
        a=x[:,:120]
        return np.c_[a,a-a.mean(0)]
    x=np.concatenate([context(a)for a,y in train])
    y=np.concatenate([b[:,2]for a,b in train])
    tests=[context(features(v["source"],v["baseline"],v["actions"]))for v in hold]
    z=np.concatenate(tests)
    boundaries=np.cumsum([len(a)for a in tests])[:-1]
    ends=np.cumsum([len(a)for a,b in train])
    records=[]
    last=set()
    for k in [96,282,547,941,1336,2126]:
        end=ends[k-1]
        m=HistGradientBoostingClassifier(max_iter=100,max_leaf_nodes=15,min_samples_leaf=15,
            learning_rate=.09,l2_regularization=1.,random_state=33,early_stopping=False)
        m.fit(x[:end],y[:end])
        values=m.predict_proba(z)[:,1]
        trainpred=m.predict_proba(x[:end])[:,1]
        wins={i for i,v in enumerate(np.split(trainpred,ends[:k-1]))if train[i][1][v.argmax(),2]}
        records.append(dict(n=k,train=len(wins),lost=len(last-wins),picks=[np.argsort(-v,kind="stable")[:5].tolist()for v in np.split(values,boundaries)]))
        last=wins
        print(k,len(wins),len(last),flush=True)
    seal(P/"capacity.json",records)
    seal(D/"capacity-lock.json",dict(code=sha(__file__),output=key(records)))
def grade():
    records=read(P/"capacity.json")
    require(key(records)==read(D/"capacity-lock.json")["output"],"lock")
    hold=load("growth","fresh")
    results=[]
    for rec in records:
        first=five=0
        for ids,row in zip(rec["picks"],hold,strict=True):
            ok=[bool(row["outcomes"][j]and all(row["outcomes"][j]))for j in ids]
            first+=int(any(ok[:1]))
            five+=int(any(ok))
        results.append(dict(n=rec["n"],first=first,five=five,losses=rec["lost"]))
    print(results)
    seal(D/"capacity.json",results)
if __name__=="__main__":
    with threadpool_limits(limits=1):
        if sys.argv[1]=="run":model()
        grade()
