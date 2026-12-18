"""Inductive API identification. Shuffle candidates independently of query order."""
import sys
import numpy as np
from forma import focus_intent as fi,apprentice as a
from forma.paths import *
from .focus_sources import LOCAL,OUT,PINS
from .cross_rank import data
from .cross_descriptions import LEARN,norm,strings,snake

def roster():
    require(sha(LOCAL/"roles.json")==read(OUT/"data.json")["roles"],"Changed roster")
    return read(LOCAL/"roles.json")

def fit():
    from sklearn.ensemble import ExtraTreesClassifier
    block={norm(name)for group in roster().values()for name,_,_ in group}
    samples=[];labels=[];groups=[];names=set()
    for project in LEARN:
        old,text,nv,tv=data(project)
        ids=[j for j,n in enumerate(old)if norm(n)not in block]
        names.update(norm(old[j])for j in ids)
        docs=[k for j in ids for k in (2*j,2*j+1)]
        x,_,base=fi.features([old[j]for j in ids],[text[k]for k in docs],nv[ids],tv[docs])
        rng=np.random.default_rng(744)
        for i,row in enumerate(x):
            keep=set([i//2,*rng.integers(len(ids),size=10).tolist()])
            for u in base.values():keep.update(np.argsort(-u[i])[:12].tolist())
            for j in sorted(keep):
                samples.append(row[j].copy());labels.append(int(j==i//2));groups.append(project)
        print(project,len(ids),flush=True)
        del x
    x=np.array(samples,dtype="f");y=np.array(labels);g=np.array(groups)
    def learner(n,seed):
        return ExtraTreesClassifier(n_estimators=n,min_samples_leaf=6,max_features=.28,random_state=seed,n_jobs=2)
    w=np.ones(len(y))
    for j,k in enumerate(LEARN):
        m=g!=k
        p=learner(32,900+j).fit(x[m],y[m]).predict_proba(x[~m])[:,1]
        w[~m]+=abs(y[~m]-p)
    model=learner(112,912).fit(x,y,sample_weight=w)
    f=LOCAL/"intent.npz";a.save_forest(model,f)
    require(np.allclose(a.Forest(f).predict_proba(x[:2048]),model.predict_proba(x[:2048])),"Export")
    print(seal(OUT/"intent-model.json",dict(script=sha(__file__),features=sha(fi.__file__),
        model=sha(f),names=sorted(names),tasks=int(sum(y)//2),pairs=len(x))))

def predict():
    pin=read(OUT/"intent-model.json")
    require(pin["script"]==sha(__file__)and pin["features"]==sha(fi.__file__)and
            pin["model"]==sha(LOCAL/"intent.npz"),"Changed reader")
    prev=MODELS/"transfer"
    require(sha(prev/"role.npz")==read(prev/"study.json")["files"]["role"]["weights"],"Changed control")
    old=a.Forest(prev/"role.npz");new=a.Forest(LOCAL/"intent.npz")
    answers={};sources={}
    for i,project in enumerate(PINS):
        batch=roster()[project]
        if not batch:continue
        f=LOCAL/f"signals-{i}.json"
        signals=read(f);sources[project]=sha(f)
        ids=sorted(range(len(batch)),key=lambda j:key(["candidate",batch[j][0]]))
        names=[snake(batch[j][0])for j in ids]
        require(not set(pin["names"])&set(map(norm,names)),"Training target leaked")
        texts=[];nv=[];tv=[]
        for j in ids:
            name,desc,_=batch[j]
            nv.append(signals[key(strings(snake(name),desc)[0])])
        for name,desc,_ in batch:
            for t in strings(snake(name),desc)[1:]:
                texts.append(t);tv.append(signals[key(t)])
        x,h,scores=fi.features(names,texts,np.asarray(nv,dtype="f"),np.asarray(tv,dtype="f"))
        for model,z,tag in [(old,h,"old"),(new,x,"focus")]:
            raw=model.predict_proba(z.reshape(-1,z.shape[-1]))[:,1].reshape(z.shape[:2])
            scores[tag]=fi.paired(raw)if tag=="old"else raw
        scores["blend_pair"]=fi.paired(scores["blend"])
        answers[project]={tag:[[ids[q]for q in np.argsort(-row,kind="stable")[:5]]for row in mat]
                          for tag,mat in scores.items()}
        print(project,len(names),flush=True)
    print(seal(OUT/"intent-freeze.json",dict(sensors=sources,training=sha(OUT/"intent-model.json"),
        data=sha(OUT/"data.json"),answers=seal(LOCAL/"readings.json",answers))))

if __name__=="__main__":
    fit()if sys.argv[1]=="fit"else predict()
